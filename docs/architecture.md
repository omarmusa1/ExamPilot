# Architecture and Design Rationale

## Context

ExamPilot is a single-process Flask application for individual students. A browser sends
server-rendered HTML requests to `app.py`. `ai.py` calls Groq when configured and otherwise
uses a deterministic demo generator. `db.py` creates and accesses a SQLite database.

## Architecture

See [UML diagrams](uml.md) and the source files in [docs/uml/](uml/). The component diagram
shows the deployment boundary and external provider.

## Decisions

| Decision | Rationale |
|----------|-----------|
| Flask server-rendered pages | Small project, no build step, easy local setup |
| SQLite | Zero-service local database and adequate for a single-server demo |
| Groq with demo fallback | Optional AI quality without blocking the app when no key or provider is available |
| Deterministic MCQ grading | Fast, free and reproducible; the AI is not used to judge a multiple-choice answer |
| Strict JSON validation | Prevents malformed options or invalid correct-answer indexes from reaching storage |
| Per-user ownership checks | Prevents users from reading or changing another user's quiz or attempt |
| CSRF checks on POST | Protects state-changing forms from cross-site request forgery |

## Data flow

1. The browser posts text or an upload.
2. `app.py` extracts text and calls `ai.generate_questions`.
3. `ai.py` calls Groq or the offline demo engine.
4. `app.py` validates and stores the quiz and questions.
5. The browser submits answers.
6. `app.py` grades MCQs or delegates use-case grading to `ai.py`.
7. `db.py` stores the attempt and answer rows.

## Constraints

- SQLite is intended for one application process and is not a distributed database.
- Provider calls may fail or be rate limited; demo fallback keeps the core flow usable.
- PDF extraction only handles PDFs with a text layer.
- Uploaded text is capped to protect provider and memory limits.
