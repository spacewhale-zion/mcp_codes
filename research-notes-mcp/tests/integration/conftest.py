import pytest

import database.connection as database_connection
from repositories.note_repository import NoteRepository


@pytest.fixture
def repository(tmp_path, monkeypatch):
    monkeypatch.setattr(
        database_connection,
        "DB_PATH",
        tmp_path / "test_mcp.db",
    )
    database_connection.initialize_database()
    return NoteRepository()
