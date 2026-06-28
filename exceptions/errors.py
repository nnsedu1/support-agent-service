class AppError(Exception):
    """Base class for all application-level errors."""

    def __init__(self, message: str, status_code: int = 500, error_code: str = "INTERNAL_ERROR"):
        self.message = message
        self.status_code = status_code
        self.error_code = error_code
        super().__init__(message)


class NotFoundError(AppError):
    """Raised when a requested resource is not found."""

    def __init__(self, resource: str, identifier: str | int):
        super().__init__(
            message = f"{resource} '{identifier}' not found.",
            status_code = 404,
            error_code = "NOT_FOUND"
        )

class ValidationError(AppError):
    """Raised when input data fails validation."""

    def __init__(self, message: str):
        super().__init__(
            message = message,
            status_code = 422,
            error_code = "VALIDATION_ERROR"
        )

class UnauthorizedError(AppError):
    """Raised when a request lacks valid authentication credentials."""

    def __init__(self, message: str = "Authentication required."):
        super().__init__(
            message = message,
            status_code = 401,
            error_code = "UNAUTHORIZED"
        )

class ForbiddenError(AppError):
    """Raised when the user doesn't have permission to access the resource."""

    def __init__(self, message: str = "You do not have permission to perform this action."):
        super().__init__(
            message = message,
            status_code = 403,
            error_code = "FORBIDDEN"
        )

class ConflictError(AppError):
    """Raised when the request conflicts with the current state of the resource."""

    def __init__(self, message: str):
        super().__init__(
            message = message,
            status_code = 409,
            error_code = "CONFLICT"
        )

class ServiceUnavailableError(AppError):
    """Raised when an external service is unavailable."""

    def __init__(self, service: str):
        super().__init__(
            message = f"The {service} service is currently unavailable. Try again later.",
            status_code = 503,
            error_code = "SERVICE_UNAVAILABLE"
        )