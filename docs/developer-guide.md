# Developer Guide

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
copy .env.example .env
python app.py
```

The app listens at `http://127.0.0.1:5000`. Demo mode needs no key.

## Project layout

| Path | Responsibility |
|------|----------------|
| `app.py` | Flask routes, authentication, CSRF, quiz and attempt flows |
| `ai.py` | Groq calls, JSON validation, demo generation and use-case grading |
| `db.py` | SQLite schema and connection helper |
| `templates/` | Server-rendered HTML |
| `static/` | CSS |
| `tests/` | pytest tests |
| `docs/` | Requirements, design, API, operations and ethics |

## Code style

Use Python 3.10+ and follow PEP 8. Ruff configuration is in [`pyproject.toml`](../pyproject.toml).
Run checks before a pull request:

```bash
python -m ruff check .
python -m pytest --cov --cov-report=term-missing --cov-fail-under=60
```

Keep functions focused, avoid broad exception handling, and preserve explicit errors.
Use `sqlite3.Row` and parameterized SQL. Do not log or commit secrets.

## Test strategy

- Unit tests cover JSON parsing, demo generation and short-text validation.
- Integration tests cover registration, ownership, uploads, quiz generation, attempts,
  retries, editing and deletion.
- Tests use temporary SQLite files and must not depend on a real Groq key.

## Contribution workflow

1. Create a branch from `main`.
2. Add or update tests for behavior changes.
3. Run Ruff and pytest with coverage.
4. Open a pull request; GitHub Actions must pass.
5. Request human review of AI-generated changes.

## CI

`.github/workflows/ci.yml` runs Ruff and pytest on Python 3.10 and 3.12. Coverage is
currently required to remain at or above 60%.

## Database

`db.init_db()` creates tables and adds missing columns for old databases. The database path
is `EXAMAI_DB` or `examai.db` by default. Test paths are temporary.
