import pytest

import database.connection as database_connection
from exceptions import NoteNotFoundError
from models.note import NoteCreate, NoteUpdate
from repositories.note_repository import NoteRepository
from services.note_service import NoteService


def test_note_service_with_temporary_database(tmp_path, monkeypatch):
    database_path = tmp_path / "test_mcp.db"
    monkeypatch.setattr(database_connection, "DB_PATH", database_path)
    database_connection.initialize_database()
    service = NoteService(NoteRepository())

    created_note = service.create_note(
        NoteCreate(
            title="Integration note",
            content="Initial integration content",
            tags=["integration-test"],
        )
    )
    assert service.get_note(created_note.id) == created_note

    updated_note = service.update_note(
        created_note.id,
        NoteUpdate(
            title="Updated integration note",
            content="Updated integration content",
        ),
    )
    assert updated_note.title == "Updated integration note"
    assert updated_note.content == "Updated integration content"
    assert service.search_notes("Updated integration note") == [updated_note]
    assert service.filter_notes_by_tag("integration-test") == [updated_note]

    assert service.delete_note(created_note.id) is True
    with pytest.raises(NoteNotFoundError):
        service.get_note(created_note.id)
