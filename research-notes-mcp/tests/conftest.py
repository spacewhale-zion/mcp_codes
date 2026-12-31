import pytest

from datetime import datetime, timezone
from unittest.mock import create_autospec

from models.note import Note
from repositories.note_repository import NoteRepository
from services.note_service import NoteService


@pytest.fixture
def mock_repository():

    return create_autospec(
        NoteRepository,
        instance=True,
        spec_set=True
    )


@pytest.fixture
def service(mock_repository):

    return NoteService(mock_repository)


@pytest.fixture
def sample_note():

    now = datetime.now(timezone.utc)

    return Note(
        id=1,
        title="MCP Architecture",
        content="Understanding MCP components",
        tags=["MCP", "AI"],
        created_at=now,
        updated_at=now
    )