class AppError(Exception):
    """应用基类异常"""
    code = "INTERNAL_ERROR"
    http_status = 500

    def __init__(self, message: str, detail: dict = None):
        self.message = message
        self.detail = detail or {}
        super().__init__(message)


class AuthError(AppError):
    code = "AUTH_FAILED"
    http_status = 401


class PermissionDeniedError(AppError):
    code = "PERMISSION_DENIED"
    http_status = 403


class NotFoundError(AppError):
    code = "NOT_FOUND"
    http_status = 404


class SessionLockedError(AppError):
    code = "SESSION_LOCKED"
    http_status = 409


class InvalidFileTypeError(AppError):
    code = "INVALID_FILE_TYPE"
    http_status = 400


class FileTooLargeError(AppError):
    code = "FILE_TOO_LARGE"
    http_status = 413


class AgentExecutionError(AppError):
    code = "AGENT_EXECUTION_ERROR"
    http_status = 500


class ForwardFailedError(AppError):
    code = "FORWARD_FAILED"
    http_status = 502
