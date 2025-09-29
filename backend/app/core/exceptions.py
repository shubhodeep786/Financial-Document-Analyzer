"""Custom exceptions for the application"""

from typing import Optional, Dict, Any
from fastapi import HTTPException


class AppException(HTTPException):
    """Base exception class for application errors"""

    def __init__(
        self,
        status_code: int,
        detail: str,
        error_code: Optional[str] = None,
        headers: Optional[Dict[str, Any]] = None
    ):
        super().__init__(status_code=status_code, detail=detail, headers=headers)
        self.error_code = error_code


class ValidationError(AppException):
    """Exception for validation errors"""

    def __init__(self, detail: str, field: Optional[str] = None):
        error_code = f"VALIDATION_ERROR{'_' + field.upper() if field else ''}"
        super().__init__(status_code=400, detail=detail, error_code=error_code)


class AuthenticationError(AppException):
    """Exception for authentication errors"""

    def __init__(self, detail: str = "Authentication failed"):
        super().__init__(
            status_code=401,
            detail=detail,
            error_code="AUTHENTICATION_ERROR",
            headers={"WWW-Authenticate": "Bearer"}
        )


class AuthorizationError(AppException):
    """Exception for authorization errors"""

    def __init__(self, detail: str = "Insufficient permissions"):
        super().__init__(status_code=403, detail=detail, error_code="AUTHORIZATION_ERROR")


class NotFoundError(AppException):
    """Exception for resource not found errors"""

    def __init__(self, resource: str, resource_id: Optional[str] = None):
        detail = f"{resource} not found"
        if resource_id:
            detail += f": {resource_id}"
        super().__init__(status_code=404, detail=detail, error_code="NOT_FOUND_ERROR")


class ConflictError(AppException):
    """Exception for resource conflict errors"""

    def __init__(self, detail: str):
        super().__init__(status_code=409, detail=detail, error_code="CONFLICT_ERROR")


class FileProcessingError(AppException):
    """Exception for file processing errors"""

    def __init__(self, detail: str, filename: Optional[str] = None):
        if filename:
            detail = f"Error processing file '{filename}': {detail}"
        super().__init__(status_code=400, detail=detail, error_code="FILE_PROCESSING_ERROR")


class DatabaseError(AppException):
    """Exception for database operation errors"""

    def __init__(self, detail: str, operation: Optional[str] = None):
        if operation:
            detail = f"Database {operation} failed: {detail}"
        super().__init__(status_code=500, detail=detail, error_code="DATABASE_ERROR")


class AnalysisError(AppException):
    """Exception for document analysis errors"""

    def __init__(self, detail: str):
        super().__init__(status_code=500, detail=detail, error_code="ANALYSIS_ERROR")