# Project Proposal: ExamPilot

**Course:** CS 488 - AI-First Software Engineering

**Working title:** AI Exam Generator for Students

**Tagline:** Upload your course. Test yourself. Improve.

## Team

| Member | Role |
|--------|------|
| Omar Musa | Frontend Designer |
| Hedi Ben Daoud |Backend Developer|
| Youssef Jemaa | Tester & Documentation |

## 1. Problem

Students usually study from long course PDFs and notes, but they have no quick way to check whether they actually understood the material. Writing practice questions by hand takes a lot of time, so most students only re-read their notes, which is a weak way to learn. Many quiz tools either require the content to be created manually or are built for teachers rather than for the student who just wants to revise their own course.

## 2. Target users

- **Primary:** university and high-school students who want to test themselves on their own course material.
- **Secondary (future):** study groups who want to share a quiz.

## 3. Proposed solution

A web application where the **student uploads a course file** (PDF, TXT, MD) or pastes text. An AI model generates an exam from that material: multiple choice, True/False, use cases or a mix. The student takes the exam and submits it. The system **grades it instantly**, explains each question, lets the student **retry only the questions they missed**, and shows their progress over time.

## 4. Core user stories (MVP)

1. As a student, I can create an account and log in.
2. As a student, I can upload a course file or paste text and choose the number of questions, difficulty and language.
3. As a student, I get an AI-generated exam based on my course, with the question type I choose.
4. As a student, I can edit or delete a question when the AI makes a mistake.
5. As a student, I can take the exam and submit it.
6. As a student, I see my score, the correct answers and an explanation for each question.
7. As a student, I can retry only the questions I got wrong, or retake the full exam.
8. As a student, I can see my attempts, average and best score, and which questions are hardest for me.

The full list with priorities is in [`requirements-and-backlog.md`](docs/requirements-and-backlog.md).

## 5. Out of scope for the MVP

- Long essay questions
- OCR for scanned PDFs and images
- Exam timer and anti-cheating features
- Sharing quizzes between students
- Teacher accounts and class management

## 6. How AI is used

**Inside the product:** Groq reads the course text and returns questions as structured JSON (question, options or reference answer, explanation). The application validates the format of this output before saving it. Multiple-choice and True/False answers are graded by plain code, so grading is instant, deterministic and free. Written use-case answers are graded by Groq against a reference answer, or by keyword matching in demo mode. Because format validation cannot guarantee that a question is factually correct, students can review, edit or delete questions.

**During development:** AI assistants helped with design, code, tests and documentation. Every use is recorded in [`ai-usage-log.md`](docs/ai-usage-log.md).

## 7. Technical approach

- Python and Flask for the backend
- SQLite for storage
- Server-rendered HTML and CSS for the interface
- Groq API for question generation and use-case grading, with a rule-based demo mode so the app runs without an API key
- pytest for automated tests
- GitHub Actions for linting, tests and coverage checks

Architecture and data model diagrams are in [`uml.md`](docs/uml.md).

## 7.1 Methodology

ExamPilot uses **Scrum with two-week sprints**. This is appropriate because the team is small, the deadline is fixed, and the product has several independently testable increments: authentication, quiz generation, attempts, retries and progress analytics. A sprint backlog, demo and review are used at the end of each sprint. The team may move stories between sprints, but every completed story must satisfy its acceptance criteria and pass CI.

## 8. Risks and mitigation

| Risk | Mitigation |
|------|-----------|
| AI generates wrong or ambiguous questions | Strict JSON validation, explanations on every question, and students can edit or delete questions |
| AI service is unavailable or has no API key | Demo mode fallback so the app always runs |
| Very long courses exceed the model input | The text is truncated; chunking is planned in the backlog |
| Scanned PDFs have no text | Documented limitation; OCR is in the backlog |
| Low quality of questions in demo mode | Demo mode is only a fallback; real questions need the API |
| Course text is sent to an external AI service | Students should avoid uploading personal or confidential material |

## 9. Success criteria

- A new user can go from upload to a graded exam in under two minutes.
- The app runs by following the README only.
- Core logic is covered by automated tests.
- Students can compare the score of each retake with their first attempt.

## 10. Plan to the final exam

| Phase | Goal |
|-------|------|
| Midterm | Working MVP, demo video, repository, documentation |
| After midterm | Improve question quality, add more questions to an existing quiz, exam timer |
| Before final | Scanned-PDF support, polish and user testing |
