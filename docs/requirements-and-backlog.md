# Requirements and Product Backlog

## Vision
Let any student turn their own course material into a practice exam in seconds, get instant explained feedback, and keep practising until the weak spots are gone.

## Actors
- **Student**: the only human user. Uploads courses, takes exams, reviews results.
- **AI service (Groq)**: generates questions and grades use-case answers from the course text.

## User stories

| ID | As a... | I want to... | So that... | Priority | Status |
|----|---------|--------------|-----------|----------|--------|
| US-1 | student | sign up and log in | my quizzes and progress are saved | Must | Done |
| US-2 | student | upload a .txt/.md/.pdf course or paste text | I do not retype my notes | Must | Done |
| US-3 | student | generate N MCQs with difficulty and language | I can test myself in minutes | Must | Done |
| US-4 | student | take the exam and submit it | I know how well I understand the course | Must | Done |
| US-5 | student | see my score, correct answers and explanations | I learn from my mistakes | Must | Done |
| US-6 | student | edit or delete a generated question | I can fix AI mistakes | Must | Done |
| US-7 | student | retry only the questions I missed | I practise my weak spots | Should | Done |
| US-8 | student | retake the full exam and see my improvement | I can track progress | Should | Done |
| US-9 | student | see a dashboard with attempts, average and best score | I see my overall progress | Should | Done |
| US-10 | student | see which questions are hardest for me | I know what to revise | Should | Done |
| US-11 | student | use the app without an API key (demo mode) | easy demo and testing | Should | Done |
| US-12 | student | add more questions to an existing quiz | I can extend coverage | Could | Backlog |
| US-13 | student | answer short-answer questions graded by AI | broader practice | Could | Backlog |
| US-14 | student | set a timer for exam simulation | exam-like conditions | Could | Backlog |
| US-15 | student | upload scanned PDFs / images (OCR) | support handwritten or scanned notes | Could | Backlog |
| US-16 | student | share a quiz with classmates via link | study groups | Could | Backlog |
| US-17 | student | export my results | keep a record | Could | Backlog |

## Acceptance criteria

| ID | Acceptance criteria |
|----|---------------------|
| US-1 | A valid name, email and 6+ character password create an account; duplicate emails are rejected; login creates a session; logout clears it. |
| US-2 | A student can paste text or upload `.txt`, `.md`, or `.pdf`; unsupported files return a clear error; upload size is capped at 8 MB. |
| US-3 | The student selects question count, difficulty, language and type; valid input creates a quiz and persists one row per generated question. |
| US-4 | The take-exam page includes every selected question; submission creates one attempt and one answer row per question. |
| US-5 | A result shows score, total, percentage, correct answer and explanation; unanswered questions count as wrong. |
| US-6 | A quiz owner can edit or delete a question; non-owners cannot access or mutate the quiz. |
| US-7 | Missed mode contains exactly the wrong or skipped questions from the latest attempt. |
| US-8 | A full retake creates a new attempt and compares its percentage with the previous full attempt. |
| US-9 | Dashboard totals include quizzes, attempts and average score, and show each quiz's best and latest score. |
| US-10 | Quiz detail includes attempt count and correct-rate statistics for each question. |
| US-11 | With no key, generation and use-case grading still run through the offline demo engine. |

## Functional requirements
- FR-1 Passwords are stored hashed; sessions are cookie based.
- FR-2 A user can only see and modify their own quizzes and attempts.
- FR-3 A quiz can be attempted any number of times; each attempt is stored with its answers.
- FR-4 Grading compares the chosen option with the stored correct option; unanswered counts as wrong.
- FR-5 "Missed only" mode contains exactly the questions answered wrong or skipped in the latest attempt.
- FR-6 AI output is validated (4 distinct options, one correct) before being saved.
- FR-7 If the AI call fails, the system falls back to the demo generator.
- FR-8 The current user may only read or mutate quizzes and attempts that they own.
- FR-9 All POST forms include a CSRF token in normal application mode.
- FR-10 The API key test endpoint returns a structured JSON result and never exposes the key.

## Non-functional requirements
- NFR-1 The application runs locally on Python 3.10+ after installing `requirements.txt` and running `python app.py`.
- NFR-2 The system shall keep secrets out of version control and support environment-based configuration for `SECRET_KEY` and the shared Groq key.
- NFR-3 The interface shall remain usable at common desktop and mobile viewport widths.
- NFR-4 The codebase shall be testable through an automated pytest suite with repeatable, isolated test data.
- NFR-5 The project shall enforce automated Ruff and pytest checks on every push and pull request through GitHub Actions.
- NFR-6 The automated test suite shall maintain at least 60% coverage for `app.py`, `ai.py`, and `db.py`.
- NFR-7 The system shall remain usable when an external AI provider fails by using a local demo fallback.
- NFR-8 The system shall limit uploaded file size to 8 MB to protect processing resources.
- NFR-9 The system shall protect account and session security through password hashing, signed session cookies, and CSRF protection on state-changing requests.
- NFR-10 Personal quiz and attempt data shall be protected by consistent authorization enforcement so that unauthorized users cannot access another user's records.

## Traceability

| Requirement | Test or evidence |
|-------------|-----------------|
| FR-1 / FR-2 | `test_register_login_logout`, `test_users_cannot_access_each_others_quizzes` |
| FR-3 / FR-4 | `test_full_student_flow_with_retries`, `test_unanswered_counts_as_wrong` |
| FR-5 | `test_full_student_flow_with_retries` |
| FR-6 | `test_parse_ai_json_valid_and_invalid`, `test_demo_generator_makes_valid_questions` |
| FR-7 | `test_short_text_rejected`, demo generation tests |
| NFR-1 | `README.md`, `requirements.txt` |
| NFR-2 | `.env.example`, `app.py`, `settings.html` |
| NFR-3 | `static/style.css`, responsive HTML templates |
| NFR-4 | `tests/test_app.py`, temporary SQLite databases |
| NFR-5 / NFR-6 | `.github/workflows/ci.yml`, `pyproject.toml` |
| NFR-7 | `ai.py` fallback logic and provider-failure test |
| NFR-8 | `app.py` `MAX_CONTENT_LENGTH` configuration |
| NFR-9 | `app.py` password hashing, session and CSRF logic |
| NFR-10 | `get_own_quiz`, result ownership query and `test_users_cannot_access_each_others_quizzes` |
