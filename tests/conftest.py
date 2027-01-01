"""Shared fixtures: every test gets its own temporary database and no Groq key."""
import gc
import importlib
import os
import sys
import tempfile

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


@pytest.fixture()
def client(monkeypatch):
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    monkeypatch.setenv("EXAMAI_DB", path)
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    import db
    importlib.reload(db)
    import app as app_module
    importlib.reload(app_module)
    # reload runs load_dotenv() again, which may bring a real key back from .env
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    app_module.app.config["TESTING"] = True
    yield app_module.app.test_client()
    gc.collect()
    os.remove(path)
