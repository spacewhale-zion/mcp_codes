import pytest

from models.note import NoteCreate, NoteUpdate
from exceptions import (
    InputValidationError,
    NoteNotFoundError
)
from services.note_service import NoteService


def test_dependency_injection(mock_repository):
    service = NoteService(mock_repository)

    assert service.repository is mock_repository

def test_create_note(
    service,
    mock_repository,
    sample_note
):

    # Arrange

    note_create = NoteCreate(
        title="MCP Architecture",
        content="Understanding MCP components",
        tags=["MCP", "AI"]
    )

    mock_repository.create.return_value = sample_note

    # Act

    result = service.create_note(note_create)

    # Assert

    assert result == sample_note

    mock_repository.create.assert_called_once_with(
        note_create
    )
    


def test_get_note_success(
    service,
    mock_repository,
    sample_note
):

    mock_repository.get_by_id.return_value = sample_note

    result = service.get_note(1)

    assert result == sample_note

    mock_repository.get_by_id.assert_called_once_with(1)
    
    
def test_get_note_not_found(
    service,
    mock_repository
):

    mock_repository.get_by_id.return_value = None

    with pytest.raises(NoteNotFoundError) as error:

        service.get_note(999)

    assert error.value.note_id == 999

    assert error.value.code == "NOTE_NOT_FOUND"

    mock_repository.get_by_id.assert_called_once_with(999)
    
@pytest.mark.parametrize(
    "note_id",
    [0, -1, -100]
)
def test_get_note_invalid_id(
    service,
    mock_repository,
    note_id
):

    with pytest.raises(InputValidationError) as error:

        service.get_note(note_id)

    assert error.value.details["field"] == "note_id"

    mock_repository.get_by_id.assert_not_called()
    
@pytest.mark.parametrize(
    "page,page_size,expected_offset",
    [
        (1, 20, 0),
        (2, 20, 20),
        (3, 10, 20),
        (5, 100, 400)
    ]
)
def test_list_notes_pagination(
    service,
    mock_repository,
    sample_note,
    page,
    page_size,
    expected_offset
):

    mock_repository.get_all.return_value = [sample_note]

    result = service.list_notes(
        page=page,
        page_size=page_size
    )

    assert result == [sample_note]

    mock_repository.get_all.assert_called_once_with(
        limit=page_size,
        offset=expected_offset
    )
    
    
@pytest.mark.parametrize(
    "page,page_size,expected_field",
    [
        (0, 20, "page"),
        (-1, 20, "page"),
        (1, 0, "page_size"),
        (1, 101, "page_size")
    ]
)
def test_list_notes_invalid_pagination(
    service,
    mock_repository,
    page,
    page_size,
    expected_field
):

    with pytest.raises(InputValidationError) as error:
        service.list_notes(page=page, page_size=page_size)

    assert error.value.details["field"] == expected_field
    mock_repository.get_all.assert_not_called()


def test_update_note_success(service, mock_repository, sample_note):
    note_update = NoteUpdate(title="Updated MCP Architecture")
    updated_note = sample_note.model_copy(
        update={"title": "Updated MCP Architecture"}
    )
    mock_repository.update.return_value = updated_note

    result = service.update_note(1, note_update)

    assert result == updated_note
    mock_repository.update.assert_called_once_with(1, note_update)


def test_update_note_not_found(service, mock_repository):
    note_update = NoteUpdate(title="Updated MCP Architecture")
    mock_repository.update.return_value = None

    with pytest.raises(NoteNotFoundError) as error:
        service.update_note(1, note_update)

    assert error.value.note_id == 1
    mock_repository.update.assert_called_once_with(1, note_update)


@pytest.mark.parametrize("note_id", [0, -1, -100])
def test_update_note_invalid_id(service, mock_repository, note_id):
    with pytest.raises(InputValidationError) as error:
        service.update_note(note_id, NoteUpdate(title="Updated"))

    assert error.value.details["field"] == "note_id"
    mock_repository.update.assert_not_called()


def test_update_note_empty_payload(service, mock_repository):
    with pytest.raises(InputValidationError) as error:
        service.update_note(1, NoteUpdate())

    assert error.value.details["field"] == "note_update"
    mock_repository.update.assert_not_called()


def test_update_note_null_field(service, mock_repository):
    with pytest.raises(InputValidationError) as error:
        service.update_note(1, NoteUpdate(title=None))

    assert error.value.details["field"] == "title"
    mock_repository.update.assert_not_called()


def test_update_note_empty_tags(service, mock_repository, sample_note):
    note_update = NoteUpdate(tags=[])
    updated_note = sample_note.model_copy(update={"tags": []})
    mock_repository.update.return_value = updated_note

    result = service.update_note(1, note_update)

    assert result == updated_note
    mock_repository.update.assert_called_once_with(1, note_update)


def test_delete_note_success(service, mock_repository):
    mock_repository.delete.return_value = True

    assert service.delete_note(1) is True
    mock_repository.delete.assert_called_once_with(1)


def test_delete_note_not_found(service, mock_repository):
    mock_repository.delete.return_value = False

    with pytest.raises(NoteNotFoundError) as error:
        service.delete_note(1)

    assert error.value.note_id == 1
    mock_repository.delete.assert_called_once_with(1)


@pytest.mark.parametrize("note_id", [0, -1])
def test_delete_note_invalid_id(service, mock_repository, note_id):
    with pytest.raises(InputValidationError) as error:
        service.delete_note(note_id)

    assert error.value.details["field"] == "note_id"
    mock_repository.delete.assert_not_called()


def test_delete_note_database_failure(service, mock_repository):
    mock_repository.delete.side_effect = RuntimeError("Database unavailable")

    with pytest.raises(RuntimeError, match="Database unavailable"):
        service.delete_note(1)

    mock_repository.delete.assert_called_once_with(1)


def test_delete_note_repeated_deletion(service, mock_repository):
    mock_repository.delete.side_effect = [True, False]

    assert service.delete_note(1) is True
    with pytest.raises(NoteNotFoundError) as error:
        service.delete_note(1)

    assert error.value.note_id == 1
    assert mock_repository.delete.call_count == 2


@pytest.mark.parametrize("method_name", ["search_notes", "filter_notes_by_tag"])
def test_search_and_filter_success(service, mock_repository, sample_note, method_name):
    repository_method = getattr(mock_repository, "search" if method_name == "search_notes" else "filter_by_tag")
    repository_method.return_value = [sample_note]
    method = getattr(service, method_name)

    result = method("MCP")

    assert result == [sample_note]
    repository_method.assert_called_once_with("MCP", limit=20, offset=0)


def test_search_notes_by_content(service, mock_repository, sample_note):
    mock_repository.search.return_value = [sample_note]

    result = service.search_notes("self-attention")

    assert result == [sample_note]
    mock_repository.search.assert_called_once_with(
        "self-attention", limit=20, offset=0
    )


@pytest.mark.parametrize("method_name", ["search_notes", "filter_notes_by_tag"])
def test_search_and_filter_empty_results(service, mock_repository, method_name):
    repository_method = getattr(mock_repository, "search" if method_name == "search_notes" else "filter_by_tag")
    repository_method.return_value = []

    assert getattr(service, method_name)("MCP") == []


@pytest.mark.parametrize(
    "method_name,repository_method_name",
    [("search_notes", "search"), ("filter_notes_by_tag", "filter_by_tag")],
)
def test_search_and_filter_normalization(service, mock_repository, sample_note, method_name, repository_method_name):
    repository_method = getattr(mock_repository, repository_method_name)
    repository_method.return_value = [sample_note]

    result = getattr(service, method_name)("  MCP  ")

    assert result == [sample_note]
    repository_method.assert_called_once_with("MCP", limit=20, offset=0)


@pytest.mark.parametrize(
    "method_name,repository_method_name,field",
    [("search_notes", "search", "query"), ("filter_notes_by_tag", "filter_by_tag", "tag")],
)
def test_search_and_filter_empty_input(service, mock_repository, method_name, repository_method_name, field):
    with pytest.raises(InputValidationError) as error:
        getattr(service, method_name)("   ")

    assert error.value.details["field"] == field
    getattr(mock_repository, repository_method_name).assert_not_called()


@pytest.mark.parametrize(
    "method_name,repository_method_name",
    [("search_notes", "search"), ("filter_notes_by_tag", "filter_by_tag")],
)
def test_search_and_filter_pagination(service, mock_repository, sample_note, method_name, repository_method_name):
    repository_method = getattr(mock_repository, repository_method_name)
    repository_method.return_value = [sample_note]

    result = getattr(service, method_name)("MCP", page=3, page_size=10)

    assert result == [sample_note]
    repository_method.assert_called_once_with("MCP", limit=10, offset=20)


@pytest.mark.parametrize(
    "method_name,repository_method_name,page,page_size,field",
    [
        ("search_notes", "search", 0, 20, "page"),
        ("search_notes", "search", -1, 20, "page"),
        ("search_notes", "search", 1, 0, "page_size"),
        ("search_notes", "search", 1, 101, "page_size"),
        ("filter_notes_by_tag", "filter_by_tag", 0, 20, "page"),
        ("filter_notes_by_tag", "filter_by_tag", -1, 20, "page"),
        ("filter_notes_by_tag", "filter_by_tag", 1, 0, "page_size"),
        ("filter_notes_by_tag", "filter_by_tag", 1, 101, "page_size"),
    ],
)
def test_search_and_filter_invalid_pagination(
    service, mock_repository, method_name, repository_method_name,
    page, page_size, field
):
    with pytest.raises(InputValidationError) as error:
        getattr(service, method_name)("MCP", page=page, page_size=page_size)

    assert error.value.details["field"] == field
    getattr(mock_repository, repository_method_name).assert_not_called()
