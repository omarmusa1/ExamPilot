# API and Route Reference

ExamPilot is primarily server-rendered, so most routes return HTML and use form-encoded
requests. The route table is the equivalent API reference for this application.

| Method | Route | Input | Response |
|--------|-------|-------|----------|
| GET | `/` | - | Landing page or dashboard redirect |
| GET/POST | `/register` | name, email, password | Creates session or HTML error |
| GET/POST | `/login` | email, password | Creates session or HTML error |
| POST | `/logout` | CSRF token | Clears session |
| GET/POST | `/settings` | Groq key or action=`test` | Settings HTML |
| POST | `/api/test-key` | `api_key` | JSON `{ok, message}` |
| GET | `/dashboard` | authenticated session | Dashboard HTML |
| GET/POST | `/quizzes/new` | title, text/file, num_questions, difficulty, language, qtype | Creates quiz or HTML form |
| GET | `/quizzes/<id>` | authenticated owner | Quiz detail |
| POST | `/quizzes/<id>/delete` | CSRF token | Deletes quiz |
| GET | `/quizzes/<id>/edit` | authenticated owner | Edit page |
| POST | `/quizzes/<id>/questions/<qid>` | action, question fields | Updates/deletes question |
| GET/POST | `/quizzes/<id>/take` | optional `mode=missed`, `qid`, answers | Exam form or creates attempt |
| GET | `/attempts/<id>` | authenticated owner | Result HTML |

## JSON endpoint

`POST /api/test-key` requires an authenticated session and form field `api_key`.

Success:

```json
{"ok": true, "message": "Success! Connected to GROQ and received a valid response."}
```

Failure:

```json
{"ok": false, "message": "GROQ key looks invalid or not allowed (...)."}
```

## Errors

- `400`: invalid CSRF token or invalid input.
- `401`: login failure.
- `403`: access denied.
- `404`: resource not found or not owned by the current user.

## Authentication and CSRF

Session cookies are signed with `SECRET_KEY`. Normal POST requests require a CSRF token
in the form or `X-CSRF-Token` header. Tests disable CSRF only through Flask's `TESTING`
configuration.
