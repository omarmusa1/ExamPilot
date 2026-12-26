# ExamPilot Final Presentation

The ready-to-present PowerPoint is
[ExamPilot-final-presentation.pptx](../ExamPilot-final-presentation.pptx).
This Markdown file is the editable slide outline.

## Slide 1 - Title

ExamPilot: AI-assisted self-study exams  
Team: Omar Musa, Nadhem Zribi, Hedi Ben Daoud, Youssef Jemaa

## Slide 2 - Problem

Students need quick practice from their own course material, but hand-writing questions is slow.

## Slide 3 - Project proposal and core stories

Primary user: a student preparing for an exam. Core stories: upload, generate, take, review,
retry missed questions and track progress.

## Slide 4 - Prioritized product backlog

MoSCoW priorities: Must stories are the MVP, Should stories support progress and demo use,
and Could stories are future work such as timers, OCR, sharing and export.

## Slide 5 - Acceptance criteria and non-functional requirements

Acceptance criteria define testable completion conditions for each story. NFRs cover
portability, secret security, responsive usability, testability, CI, coverage, reliability,
upload limits, session security and authorization.

## Slide 6 - Methodology

Scrum with two-week sprints. The team used incremental delivery, sprint review and acceptance
criteria because the deadline is fixed and the project has independent testable increments.

## Slide 7 - Architecture and rationale

Browser -> Flask -> `ai.py` / `db.py` -> Groq or demo engine / SQLite.

Flask and SQLite keep the MVP local and simple; Groq is optional; deterministic grading,
strict validation and demo fallback improve reliability.

## Slide 8 - UML and design views

- Use-case diagram: student interactions
- Class/data-model diagram: User, Quiz, Question, Attempt and Answer
- Sequence diagrams: quiz generation and take/retry flows
- Component diagram: browser, Flask, AI, database, Groq and demo engine

## Slide 9 - Key design decisions

- Groq with offline demo fallback
- Strict JSON validation
- Deterministic MCQ grading
- Per-user ownership and CSRF protection
- SQLite for local MVP

## Slide 10 - Implementation and code repository

- `app.py`: routes, authentication, CSRF, quiz and attempt flows
- `ai.py`: Groq calls, validation, demo generation and use-case grading
- `db.py`: SQLite schema and connection management
- `templates/` and `static/`: server-rendered interface
- `tests/`: unit and integration tests

## Slide 11 - Demonstration

Register, create a quiz from a lesson, edit a question, take the exam, review feedback,
retry missed questions and show dashboard progress.

## Slide 12 - Quality

16 tests, 66% coverage, Ruff clean, GitHub Actions on Python 3.10 and 3.12.

## Slide 13 - Refactoring

Extracted grading and question builders; reduced complexity and improved demo generation latency.

## Slide 14 - Documentation and user guide

The repository includes README, API reference, developer guide, user guide, deployment guide,
proposal, requirements, UML, refactor report, AI usage log and academic-honesty statement.

## Slide 15 - Ethics

AI can hallucinate. The app validates output, allows correction, uses demo fallback and keeps
the original course as the source of truth.

## Slide 16 - Limitations and next steps

No OCR, no distributed database, no password reset. Next: stronger provider testing, OCR,
question sharing and production key encryption.

## Slide 17 - Team, repository and submission package

Team roles, GitHub repository URL, and the complete submission package are shown.

## Slide 18 - Requirements traceability

The presentation connects user stories, acceptance criteria, functional requirements,
non-functional requirements, tests and repository evidence.

## Slide 19 - Measured refactor metrics

The presentation shows cyclomatic-complexity changes:
`take_quiz` 15 → 8, `parse_ai_json` 16 → 8, and `_generate_demo` 12 → 8.

## Slide 20 - Risks and success criteria

The presentation covers AI, provider, long-course, scanned-PDF and demo-quality risks,
along with the upload-to-grade, README-run, test and improvement success criteria.

## Slide 21 - Final submission checklist

The checklist identifies completed artifacts and explicitly marks the recorded demo and
signed academic-honesty statement as pending actions.

## Slide 22 - Questions and defense

Requirements • UML • Implementation • Tests • Refactoring • Ethics
