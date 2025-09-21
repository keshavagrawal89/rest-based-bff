"""
Response Builder - Consistent error handling and data composition.

This module demonstrates how REST APIs can provide consistent error handling
and partial data responses, similar to GraphQL's error handling patterns.
"""

from typing import Dict, Any, List, Optional, Union
from dataclasses import dataclass
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


@dataclass
class APIError:
    """Represents a single API error."""
    code: str
    message: str
    path: Optional[str] = None
    details: Optional[Dict[str, Any]] = None


class ResponseBuilder:
    """
    Builds consistent API responses with data and errors.

    This provides GraphQL-like error handling in REST:
    - Partial data delivery when some services fail
    - Consistent error format across all endpoints
    - Structured error codes for client handling
    """

    def __init__(self):
        self.data: Dict[str, Any] = {}
        self.errors: List[APIError] = []
        self.metadata: Dict[str, Any] = {}

    def add_data(self, key: str, value: Any) -> 'ResponseBuilder':
        """Add successful data to the response."""
        self.data[key] = value
        return self

    def add_error(self, code: str, message: str, path: Optional[str] = None,
                  details: Optional[Dict[str, Any]] = None) -> 'ResponseBuilder':
        """Add an error to the response."""
        error = APIError(code=code, message=message, path=path, details=details)
        self.errors.append(error)
        return self

    def add_service_error(self, service_name: str, error_details: str,
                         path: Optional[str] = None) -> 'ResponseBuilder':
        """Add a service-specific error."""
        return self.add_error(
            code=f"{service_name.upper()}_ERROR",
            message=f"{service_name} service unavailable: {error_details}",
            path=path,
            details={"service": service_name, "timestamp": datetime.utcnow().isoformat()}
        )

    def add_timeout_error(self, service_name: str, path: Optional[str] = None) -> 'ResponseBuilder':
        """Add a timeout error."""
        return self.add_error(
            code="SERVICE_TIMEOUT",
            message=f"{service_name} service timed out",
            path=path,
            details={"service": service_name, "timeout": True}
        )

    def add_validation_error(self, field: str, message: str) -> 'ResponseBuilder':
        """Add a validation error."""
        return self.add_error(
            code="VALIDATION_ERROR",
            message=message,
            path=field,
            details={"field": field, "type": "validation"}
        )

    def add_metadata(self, key: str, value: Any) -> 'ResponseBuilder':
        """Add metadata to the response."""
        self.metadata[key] = value
        return self

    def build(self) -> Dict[str, Any]:
        """Build the final response."""
        response = {"data": self.data}

        if self.errors:
            response["errors"] = [
                {
                    "code": error.code,
                    "message": error.message,
                    "path": error.path,
                    "details": error.details
                }
                for error in self.errors
            ]

        if self.metadata:
            response["meta"] = self.metadata

        return response

    def has_errors(self) -> bool:
        """Check if response has any errors."""
        return len(self.errors) > 0

    def has_data(self) -> bool:
        """Check if response has any data."""
        return len(self.data) > 0


def success_response(data: Dict[str, Any], meta: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Create a successful response."""
    builder = ResponseBuilder()
    for key, value in data.items():
        builder.add_data(key, value)

    if meta:
        for key, value in meta.items():
            builder.add_metadata(key, value)

    return builder.build()


def error_response(code: str, message: str, path: Optional[str] = None,
                  details: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Create an error-only response."""
    builder = ResponseBuilder()
    builder.add_error(code, message, path, details)
    return builder.build()


def partial_response(data: Dict[str, Any], errors: List[Dict[str, str]]) -> Dict[str, Any]:
    """Create a response with both data and errors (partial success)."""
    builder = ResponseBuilder()

    for key, value in data.items():
        builder.add_data(key, value)

    for error in errors:
        builder.add_error(
            code=error.get("code", "UNKNOWN_ERROR"),
            message=error.get("message", "An unknown error occurred"),
            path=error.get("path"),
            details=error.get("details")
        )

    return builder.build()


class ServiceComposer:
    """
    Composes responses from multiple services, handling partial failures gracefully.

    This demonstrates how REST can achieve GraphQL-like composition without the complexity.
    """

    def __init__(self):
        self.response_builder = ResponseBuilder()

    async def add_service_call(self, key: str, service_call_func, *args, **kwargs) -> 'ServiceComposer':
        """
        Add a service call to the composition.

        Args:
            key: Key for the data in the response
            service_call_func: Async function to call the service
            *args, **kwargs: Arguments for the service call
        """
        try:
            result = await service_call_func(*args, **kwargs)
            self.response_builder.add_data(key, result)
        except TimeoutError:
            self.response_builder.add_timeout_error(
                service_name=key.replace('_', ' ').title(),
                path=key
            )
        except Exception as e:
            self.response_builder.add_service_error(
                service_name=key.replace('_', ' ').title(),
                error_details=str(e),
                path=key
            )

        return self

    def build(self) -> Dict[str, Any]:
        """Build the composed response."""
        return self.response_builder.build()


# Pagination utilities
def add_pagination_meta(builder: ResponseBuilder, page: int, size: int,
                       total: int, has_next: bool = None) -> ResponseBuilder:
    """Add pagination metadata to response."""
    pagination = {
        "page": page,
        "size": size,
        "total": total,
        "pages": (total + size - 1) // size  # Ceiling division
    }

    if has_next is not None:
        pagination["has_next"] = has_next
    else:
        pagination["has_next"] = page * size < total

    return builder.add_metadata("pagination", pagination)


# Example usage
if __name__ == "__main__":
    # Test success response
    success = success_response(
        {"profile": {"name": "John Smith"}, "notifications": []},
        {"cached": True, "response_time_ms": 45}
    )
    print("Success response:", success)
    print()

    # Test error response
    error = error_response(
        "EMPLOYEE_NOT_FOUND",
        "Employee with ID emp123 not found",
        path="employee_id"
    )
    print("Error response:", error)
    print()

    # Test partial response
    partial = partial_response(
        {"profile": {"name": "John Smith"}},
        [{"code": "BENEFITS_SERVICE_DOWN", "message": "Benefits data unavailable", "path": "benefits"}]
    )
    print("Partial response:", partial)