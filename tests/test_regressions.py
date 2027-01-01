"""Tests for bug fixes, CSRF, key storage, uploads and the Groq layer (Groq is always mocked)."""
import io
import json
import re
import sqlite3
import urllib.error

import pytest

import ai
import security
from test_app import LESSON, answer_form, create_quiz, quiz_questions, register


def rows(sql, *args):
    import db
    with db.get_conn() as conn:
        return conn.execute(sql, args).fetchall()


def make_pdf(text):
    """Build a one-page PDF with a text layer."""
    stream = f"BT /F1 12 Tf 20 700 Td ({text}) Tj ET".encode()
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 600 800] /Contents 4 0 R "
        b"/Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    out, offsets = b"%PDF-1.4\n", []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(out))
        out += b"%d 0 obj\n" % number + body + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 6\n0000000000 65535 f \n"
    out += b"".join(b"%010d 00000 n \n" % o for o in offsets)
    return out + b"trailer\n<< /Size 6 /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF" % xref


def upload(client, data, name):
    return client.post(
        "/quizzes/new",
        data={"title": "File", "num_questions": 3, "file": (io.BytesIO(data), name)},
        content_type="multipart/form-data",
    )


# ------------------------------------------------------------ bug fixes

def test_retry_after_missing_everything_is_saved_as_missed(client):
    register(client)
    quiz_id = create_quiz(client, 3)
    questions = quiz_questions(quiz_id)
    client.post(f"/quizzes/{quiz_id}/take", data=answer_form(questions, set()))
    page = client.get(f"/quizzes/{quiz_id}/take?mode=missed")
    assert b'name="mode" value="missed"' in page.data
    client.post(f"/quizzes/{quiz_id}/take", data={**answer_form(questions, set()), "mode": "missed"})
    assert [r["mode"] for r in rows("SELECT mode FROM attempts ORDER BY id")] == ["full", "missed"]


def test_deleting_answered_question_keeps_old_result_complete(client):
    register(client)
    quiz_id = create_quiz(client, 4)
    questions = quiz_questions(quiz_id)
    url = client.post(f"/quizzes/{quiz_id}/take", data=answer_form(questions, {0})).headers["Location"]
    removed = questions[1]["id"]
    edit_url = f"/quizzes/{quiz_id}/questions/{removed}"
    client.post(edit_url, data={"action": "delete"})

    assert client.get(url).data.count(b'class="qnum"') == len(questions)
    assert client.get(f"/quizzes/{quiz_id}/take").data.count(b'name="qid"') == len(questions) - 1
    missed = client.get(f"/quizzes/{quiz_id}/take?mode=missed")
    assert f'name="qid" value="{removed}"'.encode() not in missed.data
    assert client.post(edit_url, data={"action": "delete"}).status_code == 404


def test_old_database_is_upgraded(tmp_path, monkeypatch):
    import db
    path = tmp_path / "old.db"
    with sqlite3.connect(path) as conn:
        conn.executescript(db.SCHEMA.replace(",\n    is_archived INTEGER NOT NULL DEFAULT 0", ""))
    conn.close()
    monkeypatch.setattr(db, "DB_PATH", str(path))
    db.init_db()
    assert "is_archived" in [r["name"] for r in rows("PRAGMA table_info(questions)")]


# ------------------------------------------------------- security and key

def test_csrf_token_is_required(client):
    client.application.config["TESTING"] = False
    form = {"name": "Stu", "email": "s@x.com", "password": "secret123"}
    assert client.post("/register", data=form).status_code == 400
    token = re.search(r'name="csrf_token" value="(\w+)"', client.get("/register").text).group(1)
    assert client.post("/register", data={**form, "csrf_token": token}).status_code == 302


def test_api_key_is_encrypted_and_never_sent_back(client):
    register(client)
    client.post("/settings", data={"api_key": "gsk_secret_value"})
    stored = rows("SELECT api_key FROM users")[0]["api_key"]
    assert stored.startswith("enc:") and "gsk_secret_value" not in stored
    assert b"gsk_secret_value" not in client.get("/settings").data
    client.post("/settings", data={"api_key": ""})
    assert rows("SELECT api_key FROM users")[0]["api_key"] == stored
    client.post("/settings", data={"action": "remove"})
    assert rows("SELECT api_key FROM users")[0]["api_key"] == ""


def test_saved_key_is_used_for_the_connection_test(client, monkeypatch):
    register(client)
    client.post("/settings", data={"api_key": "gsk_saved"})
    monkeypatch.setattr(ai, "test_api_key", lambda _provider, key: (key == "gsk_saved", "checked"))
    assert client.post("/api/test-key").get_json()["ok"] is True


def test_key_helpers():
    token = security.encrypt_key("abc", "secret-1")
    assert security.decrypt_key(token, "secret-1") == "abc"
    assert security.decrypt_key(token, "secret-2") == ""
    assert security.decrypt_key("old-plain-key", "secret-1") == "old-plain-key"
    assert security.encrypt_key("", "secret-1") == ""


# --------------------------------------------------------------- uploads

def test_pdf_upload(client):
    register(client)
    assert upload(client, make_pdf(LESSON), "course.pdf").status_code == 302
    assert "Photosynthesis" in rows("SELECT source_text FROM quizzes")[0]["source_text"]


def test_broken_pdf_and_large_file(client):
    register(client)
    assert upload(client, b"%PDF-broken", "course.pdf").status_code == 400
    assert upload(client, b"a" * (9 * 1024 * 1024), "course.txt").status_code == 413


# --------------------------------------------------- other question types

def test_true_false_and_use_case_flow(client):
    register(client)
    client.post("/quizzes/new", data={"title": "Mix", "text": LESSON, "num_questions": 6, "qtype": "mixed"})
    questions = quiz_questions(1)
    by_type = {q["qtype"]: q for q in questions}
    form = {"qid": [str(q["id"]) for q in questions]}
    form.update({f"q{q['id']}": q["correct"] for q in questions if q["qtype"] != "use_case"})
    form.update({f"t{q['id']}": q["model_answer"] for q in questions if q["qtype"] == "use_case"})
    url = client.post("/quizzes/1/take", data=form).headers["Location"]
    attempt = rows("SELECT * FROM attempts")[0]
    assert attempt["score"] == attempt["total"]
    assert b"Reference answer" in client.get(url).data

    base = "/quizzes/1/questions/"
    client.post(f"{base}{by_type['true_false']['id']}", data={"text": "New TF", "correct": "B"})
    client.post(f"{base}{by_type['use_case']['id']}",
                data={"text": "New UC", "scenario": "S", "model_answer": "M"})
    assert {"New TF", "New UC"} <= {q["text"] for q in quiz_questions(1)}


@pytest.mark.parametrize("qtype", ["mcq", "true_false", "use_case"])
def test_invalid_edit_changes_nothing(client, qtype):
    register(client)
    client.post("/quizzes/new", data={"text": LESSON, "num_questions": 1, "qtype": qtype})
    before = tuple(quiz_questions(1)[0])
    page = client.post(f"/quizzes/1/questions/{before[0]}", data={"text": ""}, follow_redirects=True)
    assert b"required" in page.data
    assert tuple(quiz_questions(1)[0]) == before


# ------------------------------------------------------ Groq layer, mocked

GOOD = {"questions": [{"text": "Q?", "options": ["a", "b", "c", "d"], "correct": 1, "explanation": "x"}]}
USER = {"api_key": "gsk_test"}


class FakeResponse(io.BytesIO):
    """Small stand-in for the urllib response context manager."""


def reply(payload):
    return FakeResponse(json.dumps(payload).encode())


def chat(content):
    return reply({"choices": [{"message": {"content": json.dumps(content)}}]})


def http_error(code, message):
    body = io.BytesIO(json.dumps({"error": {"message": message}}).encode())
    return urllib.error.HTTPError("https://api.groq.com", code, message, {}, body)


@pytest.fixture()
def groq(monkeypatch):
    """Queue fake Groq replies; returns (queue, requests that were sent)."""
    queue, sent = [], []

    def fake_urlopen(request, **_kwargs):
        sent.append(request)
        item = queue.pop(0)
        if isinstance(item, Exception):
            raise item
        return item

    monkeypatch.setattr(ai.urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setattr(ai.time, "sleep", lambda _seconds: None)
    monkeypatch.delenv("GROQ_MODEL", raising=False)
    return queue, sent


def test_groq_generation(groq):
    queue, sent = groq
    queue.append(chat(GOOD))
    questions, engine, note = ai.generate_questions(LESSON, 1, user=USER)
    assert (engine, note, questions[0]["correct"]) == ("groq", None, "B")
    assert sent[0].get_header("Authorization") == "Bearer gsk_test"


def test_groq_retries_when_busy(groq):
    queue, sent = groq
    queue.extend([http_error(503, "busy"), chat(GOOD)])
    assert ai.generate_questions(LESSON, 1, user=USER)[1] == "groq"
    assert len(sent) == 2


def test_groq_asks_again_after_invalid_questions(groq):
    queue, _sent = groq
    queue.extend([chat({"questions": []}), chat(GOOD)])
    assert ai.generate_questions(LESSON, 1, user=USER)[1] == "groq"


def test_groq_plain_mode_after_json_error(groq):
    queue, sent = groq
    queue.extend([http_error(400, "Failed to generate JSON"), chat(GOOD)])
    assert ai.generate_questions(LESSON, 1, user=USER)[1] == "groq"
    assert b"response_format" not in sent[1].data


def test_groq_discovers_another_model(groq):
    queue, sent = groq
    queue.extend([http_error(404, "no model"), http_error(404, "no model"),
                  reply({"data": [{"id": "llama-new-70b"}, {"id": "whisper-large"}]}), chat(GOOD)])
    assert ai.generate_questions(LESSON, 1, user=USER)[1] == "groq"
    assert json.loads(sent[-1].data)["model"] == "llama-new-70b"


def test_network_failure_falls_back_to_demo(groq):
    queue, _sent = groq
    queue.extend([urllib.error.URLError("offline")] * 2)
    _questions, engine, note = ai.generate_questions(LESSON, 2, user=USER)
    assert engine == "demo" and "Network error" in note


def test_groq_grading_limits_scores_and_fills_gaps(groq):
    queue, _sent = groq
    items = [{"id": i, "answer": "water roots", "model_answer": "water roots"} for i in (1, 2)]
    queue.append(chat({"grades": [{"id": 1, "score": 7, "feedback": "Good"}]}))
    results, engine, _note = ai.grade_use_cases(items, user=USER)
    assert engine == "groq"
    assert results[1] == {"score": 1.0, "feedback": "Good"}
    assert "Keyword match" in results[2]["feedback"]


def test_groq_grading_failure_uses_keywords(groq):
    queue, _sent = groq
    queue.append(http_error(401, "bad key"))
    _results, engine, note = ai.grade_use_cases(
        [{"id": 1, "answer": "water", "model_answer": "water"}], user=USER)
    assert engine == "demo" and "failed" in note


@pytest.mark.parametrize("code, ok", [(401, False), (404, False), (429, True)])
def test_key_check_messages(monkeypatch, code, ok):
    def fail(*_args):
        raise ai.HttpError(code, "message")

    monkeypatch.setattr(ai, "_call_provider", fail)
    assert ai.test_api_key("groq", "gsk_test")[0] is ok
    assert ai.test_api_key("groq", "")[0] is False
