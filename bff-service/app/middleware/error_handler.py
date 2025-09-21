"""
Error Handler Middleware - Consistent error responses.
"""

import logging
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

logger = logging.getLogger(__name__)


class ErrorHandlerMiddleware(BaseHTTPMiddleware):
    """Middleware for consistent error handling."""

    async def dispatch(self, request: Request, call_next):
        try:
            response = await call_next(request)
            return response
        except Exception as exc:
            logger.error(f"Unhandled exception: {exc}")
            return JSONResponse(
                status_code=500,
                content={
                    "data": None,
                    "errors": [
                        {
                            "code": "INTERNAL_ERROR",
                            "message": "An internal error occurred",
                            "path": request.url.path
                        }
                    ]
                }
            )