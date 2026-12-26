# Deployment and Operations

## Local deployment

1. Install Python 3.10 or newer.
2. Create and activate a virtual environment.
3. Run `python -m pip install -r requirements.txt`.
4. Copy `.env.example` to `.env`.
5. Set a long random `SECRET_KEY`.
6. Optionally set `GROQ_API_KEY`.
7. Run `python app.py`.

## Configuration

| Variable | Required | Purpose |
|----------|----------|---------|
| `SECRET_KEY` | Recommended | Signs session cookies |
| `GROQ_API_KEY` | No | Shared provider key; demo mode is used when absent |
| `GROQ_MODEL` | No | Preferred Groq model |
| `EXAMAI_DB` | No | SQLite database path |

Never commit `.env`. User-specific keys are stored in the SQLite `users.api_key` column
and should be encrypted in production; the current MVP is intended for local/demo use.

## Production considerations

- Use a real WSGI server rather than Flask's development server.
- Put the app behind HTTPS and configure secure session cookies.
- Replace SQLite with a managed database for concurrent or multi-server deployment.
- Encrypt API keys at rest and restrict database file permissions.
- Add centralized logs and provider usage monitoring.
- Use a persistent volume for the SQLite database if deployed as a container.

## Backup and recovery

Back up the SQLite file while the application is stopped or use SQLite backup APIs.
Restore the file to the configured `EXAMAI_DB` path and verify `db.init_db()` completes.
