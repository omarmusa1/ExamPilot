# Ethics and AI Usage Reflection

## Purpose and risks

ExamPilot uses Groq to turn course text into practice questions and to grade use-case answers.
This can help students revise, but generated questions may be wrong, ambiguous or biased.
The app therefore validates JSON, exposes explanations, lets the student edit or delete
questions, and uses deterministic code for multiple-choice grading.

The main risks are:

- **Hallucination:** an AI may invent facts or an incorrect answer.
- **Privacy:** course text and API keys may be sensitive.
- **Reliability:** provider outages or rate limits may interrupt generation.
- **Fairness:** a model may favor a language, style or level of difficulty.
- **Over-reliance:** students may trust a generated explanation without checking the source.

## Controls

The project uses demo fallback, strict output validation, a 8 MB upload cap, per-user ownership
checks, hashed passwords, CSRF protection and environment-based secret configuration.
The user guide explains that the AI is a study aid and that the original course remains the
authoritative source. The student can edit generated questions.

## Intellectual property and licenses

Course files remain the student's responsibility. The project does not copy or redistribute
uploaded material. The app sends only the required course excerpt to Groq when a key is
configured. Third-party package licenses are governed by their installed packages. AI output
must be checked for license or copyright concerns before reuse outside the app.

## AI in development

AI assistants were used to review requirements, suggest code and draft documentation.
All generated changes were reviewed by a human, tested and edited. The AI usage log records
tools, prompt summaries and which outputs were generated directly versus manually reviewed.

## Responsible-use conclusion

AI improves speed but does not replace human judgment. The project keeps the AI optional,
shows fallback behavior, tests critical flows and preserves a clear path for the student to
correct generated content.
