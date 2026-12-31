from typing import Any


class ApplicationError(Exception):

    def __init__(
        self,
        message: str,
        code: str = "APPLICATION_ERROR",
        details: dict[str, Any] | None = None
    ) -> None:

        self.message = message

        self.code = code

        self.details = details.copy() if details is not None else {}
        

        super().__init__(message)
        
        
    def to_dict(self) -> dict[str, Any]:

        return {
            "message": self.message,
            "code": self.code,
            "details": self.details.copy()
        }

class InputValidationError(ApplicationError):

    def __init__(
        self,
        message: str,
        field: str | None = None
    ) -> None:
    
        details = {"field": field} if field is not None else {}

        super().__init__(
            message=message,
            code="VALIDATION_ERROR",
            details=details
        )
