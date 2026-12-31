import pytest

from exceptions import (
    ApplicationError,
    ConflictError,
    InputValidationError,
    NoteNotFoundError,
)


def test_application_error_defaults():
    error = ApplicationError("Something failed")

    assert error.message == "Something failed"
    assert error.code == "APPLICATION_ERROR"
    assert error.details == {}
    assert str(error) == "Something failed"


def test_note_not_found_error():
    error = NoteNotFoundError(100)

    assert isinstance(error, ApplicationError)
    assert error.note_id == 100
    assert error.code == "NOTE_NOT_FOUND"
    assert error.message == "Note with ID 100 not found"
    assert error.details["note_id"] == 100


def test_input_validation_error():
    error = InputValidationError("Invalid page size", field="page_size")

    assert isinstance(error, ApplicationError)
    assert error.code == "VALIDATION_ERROR"
    assert error.message == "Invalid page size"
    assert error.details["field"] == "page_size"


def test_exception_serialization():
    error = NoteNotFoundError(10)

    assert error.to_dict() == {
        "code": "NOTE_NOT_FOUND",
        "message": "Note with ID 10 not found",
        "details": {"note_id": 10},
    }


def test_conflict_error():
    error = ConflictError(
        message="Resource already exists",
        details={"title": "MCP Architecture"},
    )

    assert isinstance(error, ApplicationError)
    assert error.code == "RESOURCE_CONFLICT"
    assert error.message == "Resource already exists"
    assert error.details["title"] == "MCP Architecture"


def test_exception_inheritance():
    with pytest.raises(ApplicationError) as error:
        raise NoteNotFoundError(100)

    assert isinstance(error.value, NoteNotFoundError)
    assert error.value.code == "NOTE_NOT_FOUND"


def test_default_details_are_isolated():
    first_error = ApplicationError("First error")
    second_error = ApplicationError("Second error")

    first_error.details["field"] = "title"

    assert second_error.details == {}
