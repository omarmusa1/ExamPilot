import io
import os
import secrets
import sqlite3
from functools import wraps

from dotenv import load_dotenv
from flask import (Flask, abort, flash, g, jsonify, redirect, render_template,
                   request, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

load_dotenv()

import ai  # noqa: E402
import db  # noqa: E402
import security  # noqa: E402

app = Flask(__name__)
# Without SECRET_KEY in .env a random key is used (sessions reset on restart) instead of a guessable default.
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024  # 8 MB uploads

db.init_db()

TYPE_LABELS = {"mcq": "Multiple choice", "true_false": "True / False", "use_case": "Use case"}
DIFFICULTIES = ("easy", "medium", "hard")


@app.template_filter("pts")
def fmt_points(value):
    """3.0 -> '3', 2.5 -> '2.5'"""
    try:
        v = float(value)
    except (TypeError, ValueError):
        return value
    return str(int(v)) if v == int(v) else f"{v:.1f}"


# ------------------------------------------------------------- helpers

@app.context_processor
def inject_globals():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(16)
    return {
        "csrf_token": session["csrf_token"],
        "current_user": g.get("user"),
        "ai_engine": ai.engine_name(g.get("user")),
        "type_labels": TYPE_LABELS,
    }


def load_user(conn, user_id):
    """Return the user as a dict with the API key decrypted, or None."""
    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if row is None:
        return None
    user = dict(row)
    user["api_key"] = security.decrypt_key(user["api_key"], app.config["SECRET_KEY"])
    return user


@app.before_request
def load_user_and_check_csrf():
    g.user = None
    if "user_id" in session:
        with db.get_conn() as conn:
            g.user = load_user(conn, session["user_id"])
    if request.method == "POST" and not app.config.get("TESTING"):
        token = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token")
        if not token or token != session.get("csrf_token"):
            abort(400, "Invalid or missing CSRF token. Reload the page and try again.")


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            flash("Please log in first.", "error")
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped


def get_own_quiz(conn, quiz_id):
    quiz = conn.execute(
        "SELECT * FROM quizzes WHERE id = ? AND user_id = ?", (quiz_id, g.user["id"])
    ).fetchone()
    if quiz is None:
        abort(404)
    return quiz


def extract_text(upload):
    """Read text from an uploaded .txt / .md / .pdf file."""
    if not upload or not upload.filename:
        return ""
    name = upload.filename.lower()
    data = upload.read()
    if name.endswith(".pdf"):
        from pypdf import PdfReader

        reader = PdfReader(io.BytesIO(data))
        return "\n".join((page.extract_text() or "") for page in reader.pages)
    if name.endswith((".txt", ".md")):
        return data.decode("utf-8", errors="ignore")
    raise ValueError("Unsupported file type. Upload a .txt, .md or .pdf file.")


def missed_question_ids(conn, quiz_id, user_id):
    """Questions the student got wrong (or skipped, or scored below the pass mark) in the latest attempt."""
    last = conn.execute(
        "SELECT id FROM attempts WHERE quiz_id = ? AND user_id = ? ORDER BY id DESC LIMIT 1",
        (quiz_id, user_id),
    ).fetchone()
    if last is None:
        return []
    rows = conn.execute(
        """SELECT a.question_id FROM answers a
           JOIN questions q ON q.id = a.question_id
           WHERE a.attempt_id = ? AND a.is_correct = 0 AND q.is_archived = 0
           ORDER BY q.position""",
        (last["id"],),
    ).fetchall()
    return [r["question_id"] for r in rows]


def grade_submission(questions, form, user):
    """Grade a submitted form and return database-ready answer rows."""
    written, items = {}, []
    for q in questions:
        if q["qtype"] == "use_case":
            answer = (form.get(f"t{q['id']}") or "").strip()[:4000]
            written[q["id"]] = answer
            if answer:
                items.append({
                    "id": q["id"],
                    "scenario": q["scenario"],
                    "question": q["text"],
                    "model_answer": q["model_answer"],
                    "answer": answer,
                })

    ai_results, _engine, grade_note = (
        ai.grade_use_cases(items, user=user) if items else ({}, None, None)
    )
    graded, total_points = [], 0.0
    for q in questions:
        if q["qtype"] == "use_case":
            answer = written.get(q["id"], "")
            if answer:
                result = ai_results.get(q["id"]) or {
                    "score": 0.0,
                    "feedback": "Could not be graded automatically.",
                }
                points, feedback = result["score"], result["feedback"]
            else:
                points, feedback = 0.0, "No answer given."
            ok = 1 if points >= ai.PASS_MARK else 0
            graded.append((q["id"], None, answer, ok, points, feedback))
        else:
            chosen = form.get(f"q{q['id']}")
            if chosen not in ("A", "B", "C", "D"):
                chosen = None
            ok = 1 if chosen == q["correct"] else 0
            points = float(ok)
            graded.append((q["id"], chosen, "", ok, points, ""))
        total_points += points
    return graded, total_points, grade_note


# ---------------------------------------------------------------- auth

@app.route("/")
def index():
    if g.user:
        return redirect(url_for("dashboard"))
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or "@" not in email or len(password) < 6:
            flash("Fill all fields correctly (password: 6+ characters).", "error")
            return render_template("register.html"), 400
        try:
            with db.get_conn() as conn:
                cur = conn.execute(
                    "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                    (name, email, generate_password_hash(password)),
                )
            session.clear()
            session["user_id"] = cur.lastrowid
            return redirect(url_for("dashboard"))
        except sqlite3.IntegrityError:
            flash("That email is already registered.", "error")
            return render_template("register.html"), 400
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        with db.get_conn() as conn:
            user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            return redirect(url_for("dashboard"))
        flash("Wrong email or password.", "error")
        return render_template("login.html"), 401
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("index"))


# ------------------------------------------------------------ settings & API Test

def save_api_key(api_key):
    """Encrypt and store the key of the current user. An empty key switches to demo mode."""
    with db.get_conn() as conn:
        conn.execute(
            "UPDATE users SET ai_provider = ?, api_key = ? WHERE id = ?",
            ("groq" if api_key else "demo",
             security.encrypt_key(api_key, app.config["SECRET_KEY"]), g.user["id"]),
        )


@app.route("/settings", methods=["GET", "POST"])
@login_required
def settings():
    """The saved key is never sent back to the browser; the page only says whether one exists."""
    if request.method == "POST":
        api_key = request.form.get("api_key", "").strip()
        action = request.form.get("action", "save")
        if action == "test":
            ok, msg = ai.test_api_key("groq", api_key or g.user["api_key"])
            flash(msg, "success" if ok else "error")
            return render_template("settings.html", has_key=bool(g.user["api_key"]))
        if action == "remove":
            save_api_key("")
            flash("API key removed. The app is now in offline demo mode.", "success")
        elif api_key:
            save_api_key(api_key)
            flash("Groq API key saved.", "success")
        else:
            flash("No new key entered. Nothing was changed.", "success")
        return redirect(url_for("dashboard"))
    return render_template("settings.html", has_key=bool(g.user["api_key"]))


@app.route("/api/test-key", methods=["POST"])
@login_required
def api_test_key():
    api_key = request.form.get("api_key", "").strip() or g.user["api_key"]
    ok, msg = ai.test_api_key("groq", api_key)
    return jsonify({"ok": ok, "message": msg})


# ------------------------------------------------------------ dashboard

@app.route("/dashboard")
@login_required
def dashboard():
    with db.get_conn() as conn:
        quizzes = conn.execute(
            """SELECT z.*,
                      (SELECT COUNT(*) FROM questions q
                         WHERE q.quiz_id = z.id AND q.is_archived = 0) AS n_questions,
                      (SELECT COUNT(*) FROM attempts a WHERE a.quiz_id = z.id) AS n_attempts,
                      (SELECT MAX(100.0 * a.score / a.total) FROM attempts a
                         WHERE a.quiz_id = z.id AND a.total > 0) AS best_pct,
                      (SELECT 100.0 * a.score / a.total FROM attempts a
                         WHERE a.quiz_id = z.id AND a.total > 0 ORDER BY a.id DESC LIMIT 1) AS last_pct
               FROM quizzes z WHERE z.user_id = ? ORDER BY z.id DESC""",
            (g.user["id"],),
        ).fetchall()
        totals = conn.execute(
            """SELECT COUNT(*) AS n, AVG(100.0 * score / total) AS avg_pct
               FROM attempts WHERE user_id = ? AND total > 0""",
            (g.user["id"],),
        ).fetchone()
    stats = {
        "quizzes": len(quizzes),
        "attempts": totals["n"],
        "average": totals["avg_pct"] or 0,
    }
    return render_template("dashboard.html", quizzes=quizzes, stats=stats)


# ----------------------------------------------------------- quizzes

def read_quiz_form(form):
    """Return clean generation options from the new-quiz form."""
    try:
        num = int(form.get("num_questions", 5))
    except ValueError:
        num = 5
    qtype = form.get("qtype", "mcq")
    difficulty = form.get("difficulty", "medium")
    return {
        "title": form.get("title", "").strip() or "Untitled quiz",
        "num": num,
        "qtype": qtype if qtype in ai.CHOICES else "mcq",
        "difficulty": difficulty if difficulty in DIFFICULTIES else "medium",
        "language": form.get("language", "").strip()[:60] or "same as the text",
    }


def save_quiz(title, text, engine, questions):
    """Store a quiz with its questions and return the new quiz id."""
    with db.get_conn() as conn:
        quiz_id = conn.execute(
            "INSERT INTO quizzes (user_id, title, source_text, generated_by) VALUES (?, ?, ?, ?)",
            (g.user["id"], title, text, engine),
        ).lastrowid
        conn.executemany(
            """INSERT INTO questions
               (quiz_id, position, qtype, scenario, text, option_a, option_b, option_c, option_d,
                correct, model_answer, explanation)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            [(quiz_id, i, q["qtype"], q["scenario"], q["text"], *q["options"],
              q["correct"], q["model_answer"], q["explanation"])
             for i, q in enumerate(questions, start=1)],
        )
    return quiz_id


@app.route("/quizzes/new", methods=["GET", "POST"])
@login_required
def new_quiz():
    if request.method == "GET":
        return render_template("new_quiz.html")
    options = read_quiz_form(request.form)
    try:
        uploaded = extract_text(request.files.get("file"))
    except Exception as exc:
        flash(f"Could not read the file: {exc}", "error")
        return render_template("new_quiz.html"), 400
    text = (request.form.get("text", "").strip() + "\n\n" + uploaded).strip()
    try:
        questions, engine, note = ai.generate_questions(
            text, options["num"], options["difficulty"], options["language"],
            options["qtype"], user=g.user,
        )
    except ai.GenerationError as exc:
        flash(str(exc), "error")
        return render_template("new_quiz.html"), 400

    quiz_id = save_quiz(options["title"], text, engine, questions)
    flash(f"Your quiz is ready: {len(questions)} questions ({engine} engine).", "success")
    if note:
        flash(note, "error")
    if options["qtype"] == "use_case" and options["num"] > ai.MAX_USE_CASES:
        flash(f"Use-case quizzes are limited to {ai.MAX_USE_CASES} questions.", "error")
    return redirect(url_for("quiz_detail", quiz_id=quiz_id))


@app.route("/quizzes/<int:quiz_id>")
@login_required
def quiz_detail(quiz_id):
    with db.get_conn() as conn:
        quiz = get_own_quiz(conn, quiz_id)
        n_questions = conn.execute(
            "SELECT COUNT(*) FROM questions WHERE quiz_id = ? AND is_archived = 0", (quiz_id,)
        ).fetchone()[0]
        attempts = conn.execute(
            "SELECT * FROM attempts WHERE quiz_id = ? AND user_id = ? ORDER BY id DESC",
            (quiz_id, g.user["id"]),
        ).fetchall()
        per_question = conn.execute(
            """SELECT q.position, q.text, q.qtype,
                      COUNT(a.id) AS tries,
                      COALESCE(SUM(a.is_correct), 0) AS right_count
               FROM questions q
               LEFT JOIN answers a ON a.question_id = q.id
                    AND a.attempt_id IN (SELECT id FROM attempts WHERE user_id = ?)
               WHERE q.quiz_id = ? AND q.is_archived = 0 GROUP BY q.id ORDER BY q.position""",
            (g.user["id"], quiz_id),
        ).fetchall()
        missed = missed_question_ids(conn, quiz_id, g.user["id"])
    return render_template(
        "quiz_detail.html", quiz=quiz, n_questions=n_questions, attempts=attempts,
        per_question=per_question, n_missed=len(missed),
    )


@app.route("/quizzes/<int:quiz_id>/delete", methods=["POST"])
@login_required
def delete_quiz(quiz_id):
    with db.get_conn() as conn:
        get_own_quiz(conn, quiz_id)
        conn.execute("DELETE FROM quizzes WHERE id = ?", (quiz_id,))
    flash("Quiz deleted.", "success")
    return redirect(url_for("dashboard"))


@app.route("/quizzes/<int:quiz_id>/edit")
@login_required
def edit_quiz(quiz_id):
    with db.get_conn() as conn:
        quiz = get_own_quiz(conn, quiz_id)
        questions = conn.execute(
            "SELECT * FROM questions WHERE quiz_id = ? AND is_archived = 0 ORDER BY position", (quiz_id,)
        ).fetchall()
    return render_template("edit_quiz.html", quiz=quiz, questions=questions)


def _use_case_changes(form):
    changes = {k: form.get(k, "").strip() for k in ("scenario", "text", "model_answer")}
    if not all(changes.values()):
        return None, "Scenario, question and reference answer are required."
    return changes, None


def _true_false_changes(form):
    changes = {"text": form.get("text", "").strip(), "correct": form.get("correct", "A")}
    if changes["correct"] not in ("A", "B") or not changes["text"]:
        return None, "The statement is required and the answer must be True or False."
    return changes, None


def _mcq_changes(form):
    changes = {f"option_{k}": form.get(k, "").strip() for k in ("a", "b", "c", "d")}
    changes["text"] = form.get("text", "").strip()
    if form.get("correct", "A") not in ("A", "B", "C", "D") or not all(changes.values()):
        return None, "Question text and all four options are required."
    changes["correct"] = form.get("correct", "A")
    return changes, None


EDIT_PARSERS = {"use_case": _use_case_changes, "true_false": _true_false_changes, "mcq": _mcq_changes}


def remove_question(conn, qid):
    """Archive a question that has answers, so old results stay complete; otherwise delete it."""
    answered = conn.execute("SELECT 1 FROM answers WHERE question_id = ? LIMIT 1", (qid,)).fetchone()
    if answered:
        conn.execute("UPDATE questions SET is_archived = 1 WHERE id = ?", (qid,))
    else:
        conn.execute("DELETE FROM questions WHERE id = ?", (qid,))


@app.route("/quizzes/<int:quiz_id>/questions/<int:qid>", methods=["POST"])
@login_required
def update_question(quiz_id, qid):
    back = redirect(url_for("edit_quiz", quiz_id=quiz_id))
    with db.get_conn() as conn:
        get_own_quiz(conn, quiz_id)
        question = conn.execute(
            "SELECT qtype FROM questions WHERE id = ? AND quiz_id = ? AND is_archived = 0",
            (qid, quiz_id),
        ).fetchone()
        if question is None:
            abort(404)
        if request.form.get("action", "save") == "delete":
            remove_question(conn, qid)
            flash("Question deleted.", "success")
            return back
        changes, error = EDIT_PARSERS[question["qtype"]](request.form)
        if error:
            flash(error, "error")
            return back
        changes["explanation"] = request.form.get("explanation", "").strip()
        # Column names come from the fixed parsers above, never from the request.
        columns = ", ".join(f"{name} = ?" for name in changes)
        conn.execute(f"UPDATE questions SET {columns} WHERE id = ?", (*changes.values(), qid))
        flash("Question saved.", "success")
    return back


# -------------------------------------------------------- taking a quiz

def save_attempt(conn, quiz_id, mode, graded, total_points):
    """Store an attempt with its answers and return the attempt id."""
    attempt_id = conn.execute(
        "INSERT INTO attempts (quiz_id, user_id, score, total, mode) VALUES (?, ?, ?, ?, ?)",
        (quiz_id, g.user["id"], round(total_points, 1), len(graded), mode),
    ).lastrowid
    conn.executemany(
        """INSERT INTO answers
           (attempt_id, question_id, chosen, answer_text, is_correct, points, feedback)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        [(attempt_id, *row) for row in graded],
    )
    return attempt_id


def submit_quiz(conn, quiz_id, all_questions):
    """Grade the posted answers, store the attempt and redirect to the result."""
    posted = {int(x) for x in request.form.getlist("qid") if x.isdigit()}
    questions = [q for q in all_questions if q["id"] in posted] or all_questions
    retry = request.form.get("mode") == "missed" or len(questions) < len(all_questions)
    graded, total_points, note = grade_submission(questions, request.form, g.user)
    attempt_id = save_attempt(conn, quiz_id, "missed" if retry else "full", graded, total_points)
    if note:
        flash(note, "error")
    return redirect(url_for("result", attempt_id=attempt_id))


@app.route("/quizzes/<int:quiz_id>/take", methods=["GET", "POST"])
@login_required
def take_quiz(quiz_id):
    with db.get_conn() as conn:
        quiz = get_own_quiz(conn, quiz_id)
        questions = conn.execute(
            "SELECT * FROM questions WHERE quiz_id = ? AND is_archived = 0 ORDER BY position", (quiz_id,)
        ).fetchall()
        if not questions:
            flash("This quiz has no questions. Create a new quiz first.", "error")
            return redirect(url_for("quiz_detail", quiz_id=quiz_id))
        if request.method == "POST":
            return submit_quiz(conn, quiz_id, questions)
        missed = set()
        if request.args.get("mode") == "missed":
            missed = set(missed_question_ids(conn, quiz_id, g.user["id"]))
    if missed:
        questions = [q for q in questions if q["id"] in missed]
    has_use_case = any(q["qtype"] == "use_case" for q in questions)
    return render_template("take_quiz.html", quiz=quiz, questions=questions,
                           retry_missed=bool(missed), has_use_case=has_use_case)


@app.route("/attempts/<int:attempt_id>")
@login_required
def result(attempt_id):
    with db.get_conn() as conn:
        attempt = conn.execute(
            "SELECT * FROM attempts WHERE id = ? AND user_id = ?", (attempt_id, g.user["id"])
        ).fetchone()
        if attempt is None:
            abort(404)
        quiz = conn.execute("SELECT * FROM quizzes WHERE id = ?", (attempt["quiz_id"],)).fetchone()
        rows = conn.execute(
            """SELECT q.*, a.chosen, a.answer_text, a.is_correct, a.points, a.feedback
               FROM answers a JOIN questions q ON q.id = a.question_id
               WHERE a.attempt_id = ? ORDER BY q.position""",
            (attempt_id,),
        ).fetchall()
        previous = conn.execute(
            """SELECT 100.0 * score / total AS pct FROM attempts
               WHERE quiz_id = ? AND user_id = ? AND id < ? AND mode = 'full' AND total > 0
               ORDER BY id DESC LIMIT 1""",
            (attempt["quiz_id"], g.user["id"], attempt_id),
        ).fetchone()
    pct = round(100.0 * attempt["score"] / attempt["total"]) if attempt["total"] else 0
    n_wrong = sum(1 for r in rows if not r["is_correct"])
    delta = None
    if previous is not None and attempt["mode"] == "full":
        delta = pct - round(previous["pct"])
    return render_template("result.html", quiz=quiz, attempt=attempt, rows=rows, pct=pct,
                           n_wrong=n_wrong, delta=delta)


@app.errorhandler(403)
def forbidden(_):
    return render_template("error.html", code=403, message="You do not have access to this page."), 403


@app.errorhandler(404)
def not_found(_):
    return render_template("error.html", code=404, message="Page not found."), 404


@app.errorhandler(400)
def bad_request(e):
    return render_template("error.html", code=400, message=getattr(e, "description", "Bad request.")), 400


@app.errorhandler(413)
def file_too_large(_):
    return render_template("error.html", code=413, message="The file is larger than 8 MB."), 413


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1", port=int(os.environ.get("PORT", 5000)))
