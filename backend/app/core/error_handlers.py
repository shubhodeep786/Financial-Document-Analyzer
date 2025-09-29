"""Error handlers for consistent error responses"""

import logging
from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from app.core.exceptions import AppException

logger = logging.getLogger(__name__)


async def app_exception_handler(request: Request, exc: AppException):
    """Handle custom application exceptions"""
    logger.error(f"AppException: {exc.detail} (code: {exc.error_code})", exc_info=True)

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.error_code,
                "message": exc.detail,
                "type": exc.__class__.__name__
            }
        }
    )


async def http_exception_handler(request: Request, exc: HTTPException):
    """Handle standard HTTP exceptions"""
    logger.error(f"HTTPException: {exc.detail} (status: {exc.status_code})", exc_info=True)

    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": f"HTTP_{exc.status_code}",
                "message": exc.detail,
                "type": "HTTPException"
            }
        },
        headers=exc.headers
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle request validation errors"""
    logger.warning(f"ValidationError: {exc.errors()}")

    # Extract field-specific errors
    errors = []
    for error in exc.errors():
        field = ".".join(str(loc) for loc in error["loc"] if loc != "body")
        errors.append({
            "field": field,
            "message": error["msg"],
            "type": error["type"]
        })

    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Request validation failed",
                "type": "ValidationError",
                "details": errors
            }
        }
    )


async def generic_exception_handler(request: Request, exc: Exception):
    """Handle unexpected exceptions"""
    logger.error(f"Unexpected error: {str(exc)}", exc_info=True)

    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred",
                "type": "InternalServerError"
            }
        }
    )


def setup_exception_handlers(app):
    """Register all exception handlers with the FastAPI app"""

    # Custom application exceptions
    app.add_exception_handler(AppException, app_exception_handler)

    # Standard HTTP exceptions
    app.add_exception_handler(HTTPException, http_exception_handler)

    # Validation errors
    app.add_exception_handler(RequestValidationError, validation_exception_handler)

    # Generic fallback
    app.add_exception_handler(Exception, generic_exception_handler)