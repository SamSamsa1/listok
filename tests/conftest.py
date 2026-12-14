import os
import secrets

import pytest
from sqlalchemy import delete

from notes import create_app
from notes.models import Note, Category


@pytest.fixture
def app(tmp_path):
    url = os.getenv("TEST_DATABASE_URL") or "sqlite:///" + (tmp_path / "test.db").as_posix()
    application = create_app({"TESTING": True, "DATABASE_URL": url,
                              "CORS_ORIGIN": "https://frontend.example"})
    yield application
    application.extensions["engine"].dispose()


@pytest.fixture
def client(app):
    from hashlib import sha256
    key = secrets.token_hex(16)
    http = app.test_client()
    http.environ_base["HTTP_AUTHORIZATION"] = "Bearer " + key
    yield http
    # Удаляем только данные случайно созданного тестового блокнота.
    owner = sha256(key.encode()).hexdigest()
    with app.extensions["engine"].begin() as conn:
        for model in (Note, Category):
            conn.execute(delete(model).where(model.owner == owner))
