# ExamPilot - AI Exam Generator for Students

[![CI](https://github.com/omarmusa1/ExamPilot/actions/workflows/ci.yml/badge.svg)](https://github.com/omarmusa1/ExamPilot/actions/workflows/ci.yml)

A study tool for students. **You upload your course** (PDF, TXT, MD or pasted text), the AI writes an
exam from it (multiple choice, True/False, use cases or a mix), you take the exam, and you are **graded instantly** with an explanation for every
question. Then you can **retry only the questions you missed**, retake the full exam and track your progress.

**Team members:** _ Omar Musa, Nadhem Zribi, Hedi Ben Daoud, Youssef Jemaa_

## Features (MVP)

| User story | Status |
|---|---|
| Sign up / log in | Done |
| Upload a course file (.txt, .md, .pdf) or paste text | Done |
| Choose number of questions, difficulty and question language | Done |
| AI generates multiple-choice, True/False and use-case questions with explanations | Done |
| Edit or delete any generated question (AI can be wrong) | Done |
| Take the exam and submit | Done |
| Instant automatic grading with explanations | Done |
| Retry only the missed questions | Done |
| Retake the full exam, see improvement vs the previous attempt | Done |
| Dashboard: quizzes, attempts, average score, best/last score | Done |
| Per-question "how hard is it for me" statistics | Done |
| Demo mode (works without an API key) | Done |
| Groq mode with an API key (stored encrypted) | Done |

## Tech stack

- Python 3.10+ and Flask
- SQLite (single file, created automatically)
- Groq API for question generation and grading (free; falls back to an offline rule-based demo engine)
- Plain HTML templates + CSS (no build step)

## Install and run

```bash
# 1. Create a virtual environment (recommended)
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS / Linux

# 2. upgrade pip
python -m pip install --upgrade pip

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure (optional)
copy .env.example .env          # Windows
cp .env.example .env            # macOS / Linux
# Set a random SECRET_KEY. Set GROQ_API_KEY only if you want provider-generated questions.

# 5. Run
python app.py
```

Open http://127.0.0.1:5000

**No API key?** Nothing to configure. The app runs in *Demo mode* (badge shown in the top bar) and generates
fill-in-the-blank questions with a rule-based engine so the whole flow can be tested offline.

## Credentials

There is no default account and no password in this repository. Create your own account on the
**Sign up** page (any email format works; no email is sent). A Groq key is optional: put it in `.env`
or save it in **AI Settings**. Saved keys are encrypted with `SECRET_KEY`, so set a fixed
`SECRET_KEY` in `.env`; if it changes, enter the key again.

## System diagram

![Component diagram](docs/uml/component.svg)

## Quick demo walkthrough

1. Sign up -> **New quiz from my course** -> upload a PDF/TXT (or paste a lesson) -> **Generate my exam**.
2. (Optional) **Edit questions** to fix anything the AI got wrong.
3. **Start exam** -> answer -> **Submit** -> see your score, the correct answers and explanations.
4. Click **Retry missed questions** to practise only what you got wrong.
5. Go back to **My quizzes** to see your attempts, best score and the questions that are hardest for you.

## Run the tests

```bash
python -m ruff check .
python -m pytest --cov --cov-report=term-missing --cov-fail-under=80
```

GitHub Actions runs the same checks on Python 3.10 and 3.12.

## Project structure

```
app.py          Flask routes (auth, quizzes, attempts, results)
ai.py           Question generation (Groq + demo engine) and JSON validation
security.py     Encryption of saved API keys
db.py           SQLite schema and connection helper
templates/      HTML pages
static/         CSS
tests/          Automated tests
docs/           Requirements, UML diagrams, API, guides, AI usage log
scripts/        Benchmark, proposal PDF and presentation builders
```

## Design notes

- Multiple-choice and True/False answers are graded in code: instant, free and deterministic.
- Use-case answers are graded by Groq against a reference answer, or by keyword matching in demo mode.
- AI output is validated (4 distinct options, one valid correct index); invalid questions are dropped.
- If the Groq call fails, the app falls back to the demo engine so the student is never blocked.
- Students can edit questions because AI questions can occasionally be wrong or ambiguous.
- A quiz can be attempted many times; "missed only" retries target weak spots (spaced-repetition style practice).
- Security: hashed passwords, CSRF token on every form, per-user ownership checks on every quiz/attempt, 8 MB upload limit.

## Known limitations

- AI grading of use-case answers can be wrong; the reference answer is always shown.
- Keyword grading in demo mode is only a rough estimate.
- Scanned PDFs without a text layer are not supported (no OCR).
- Very long courses: only the first ~12,000 characters are sent to the AI per quiz.
- Single-server SQLite, intended for a demo / personal use.

## Documentation

See the [`docs/`](docs/) folder:

- [Project proposal](proposal.md)
- [Requirements and backlog](docs/requirements-and-backlog.md)
- [Sprint plan, estimates and user feedback](docs/sprint-plan.md)
- [Architecture and design rationale](docs/architecture.md)
- [UML diagrams and source](docs/uml.md)
- [API and route reference](docs/api.md) and [OpenAPI file](docs/openapi.yaml)
- [Developer guide](docs/developer-guide.md)
- [User guide](docs/user-guide.md)
- [Deployment guide](docs/deployment.md)
- [Refactor and optimization report](docs/refactor-and-optimization.md)
- [Ethics and AI usage reflection](docs/ethics-and-ai-reflection.md)
- [AI usage log](docs/ai-usage-log.md)
- [Presentation outline](docs/presentation.md), [PowerPoint slides](ExamPilot-final-presentation.pptx),
  and [demo script](docs/demo-script.md)
- [Academic honesty statement](docs/academic-honesty-statement.md)
