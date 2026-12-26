# AI Usage Log

Honest record of where AI was used in this project. "Direct output" means the AI drafted
content that was then reviewed and edited by a human before inclusion.

## AI inside the product
| Where | What | Notes |
|-------|------|-------|
| `ai.py` | Groq generates MCQs and use-case answers from the student's course text | Output is validated; the student can edit/delete questions |
| `ai.py` | Rule-based demo engine | Not AI; offline fallback so the app always runs |

## AI used to build the project

| Date | Tool | Task | Prompt summary | Direct output? | Reviewed / changed by us |
|------|------|------|----------------|----------------|--------------------------|
| 2026-11-01 | Claude | Idea validation | Asked whether an AI exam generator is feasible and practical | Yes | Team validated the user problem |
| 2026-11-01 | Claude | Submission requirements | Asked for translation of the midterm brief and a plan | Yes | Team edited scope and priorities |
| 2026-11-01 | Claude | Stack decision | Chose Flask + SQLite, English UI, demo mode | Yes | Team accepted and tested the stack |
| 2026-11-01 | Claude | First version | Generated a teacher + student version | Yes | Team pivoted to the student-only design |
| 2026-11-01 | Claude | Product pivot | Reworked the data model, routes, templates, tests and docs | Yes | Team reviewed and changed the product direction |
| 2026-12-21 | Copilot SDK in VS Code | Exam checklist implementation | Asked to apply the supplied final exam instructions to the GitHub project | Yes | Human review, tests, lint and coverage checks |

## Lessons learned
- AI-generated questions can be wrong or ambiguous, so editing questions is part of the design.
- Asking the model for strict JSON and validating it prevents broken exams.
- Grading MCQs in plain code is cheaper and more reliable than using AI.
- Rethinking who the real user is changed the product: we moved from a teacher tool to a student self-study tool.
-Claude was used as a development assistant for earlier project work. It is not the
runtime provider: the current product calls Groq through `ai.py`, and uses the local
rule-based demo engine when no Groq key is available.
