from typing import Any

from exceptions.base import ApplicationError


class NoteNotFoundError(ApplicationError):

    def __init__(self, note_id: int) -> None:

        self.note_id= note_id
        
        message = f"Note with ID {self.note_id} not found"

        super().__init__(
            message=message,
            code="NOTE_NOT_FOUND",
            details={"note_id": note_id}
        )
        
class ConflictError(ApplicationError):

    def __init__(self, message: str,details: dict[str, Any] | None = None) -> None:

        super().__init__(
            message=message,
            code="RESOURCE_CONFLICT",
            details=details
        )
