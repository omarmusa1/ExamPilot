"""Measure latency and memory of the main flows, for before/after comparison.

Usage:
    python scripts/benchmark.py                 # this version
    python scripts/benchmark.py --root ../old   # another checkout of the project
"""
import argparse
import os
import statistics
import sys
import tempfile
import time
import tracemalloc

LESSON = (
    "Photosynthesis is the process by which green plants convert sunlight into chemical energy. "
    "Chlorophyll inside the chloroplasts absorbs sunlight during the light reactions. "
    "The Calvin cycle uses carbon dioxide and energy to build glucose molecules. "
    "Oxygen is released into the atmosphere as a by-product of photosynthesis. "
    "Plants store the extra glucose as starch inside their roots, stems and leaves. "
    "Stomata are tiny pores on leaves that allow gases to enter and leave the plant. "
    "Water is absorbed by the roots and transported upward through the xylem vessels."
)
QUIZZES, QUESTIONS, ATTEMPTS = 200, 10, 5


def seed(db):
    """One user with many quizzes, attempts and answers."""
    with db.get_conn() as conn:
        conn.execute("INSERT INTO users (id, name, email, password_hash) VALUES (1, 'Bench', 'b@x.com', 'x')")
        attempt_id = 0
        for quiz_id in range(1, QUIZZES + 1):
            conn.execute("INSERT INTO quizzes (id, user_id, title, source_text) VALUES (?, 1, 'Quiz', 'text')",
                         (quiz_id,))
            first = (quiz_id - 1) * QUESTIONS + 1
            question_ids = range(first, first + QUESTIONS)
            conn.executemany(
                "INSERT INTO questions (id, quiz_id, position, text) VALUES (?, ?, ?, 'Question')",
                [(qid, quiz_id, i) for i, qid in enumerate(question_ids, start=1)])
            for _ in range(ATTEMPTS):
                attempt_id += 1
                conn.execute("INSERT INTO attempts (id, quiz_id, user_id, score, total) VALUES (?, ?, 1, 5, ?)",
                             (attempt_id, quiz_id, QUESTIONS))
                conn.executemany(
                    "INSERT INTO answers (attempt_id, question_id, chosen, is_correct) VALUES (?, ?, 'A', ?)",
                    [(attempt_id, qid, qid % 2) for qid in question_ids])


def measure(name, func, runs=30):
    func()  # warm-up
    times = []
    for _ in range(runs):
        start = time.perf_counter()
        func()
        times.append((time.perf_counter() - start) * 1000)
    tracemalloc.start()
    func()
    peak = tracemalloc.get_traced_memory()[1] / 1024
    tracemalloc.stop()
    print(f"{name:<28}{statistics.median(times):>10.2f} ms{peak:>12.1f} KiB peak")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=os.path.join(os.path.dirname(__file__), ".."))
    root = os.path.abspath(parser.parse_args().root)
    sys.path.insert(0, root)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        os.environ["EXAMAI_DB"] = os.path.join(folder, "bench.db")
        import ai
        import app as app_module
        import db
        os.environ.pop("GROQ_API_KEY", None)
        seed(db)
        client = app_module.app.test_client()
        with client.session_transaction() as session:
            session["user_id"] = 1

        def get(url):
            assert client.get(url).status_code == 200

        print(f"Project: {root}\nData: {QUIZZES} quizzes, {QUIZZES * ATTEMPTS} attempts")
        measure("Dashboard", lambda: get("/dashboard"))
        measure("Quiz detail", lambda: get(f"/quizzes/{QUIZZES}"))
        measure("Result page", lambda: get(f"/attempts/{QUIZZES * ATTEMPTS}"))
        measure("Demo generation x100", lambda: [ai.generate_questions(LESSON, 4) for _ in range(100)])


if __name__ == "__main__":
    main()
