"""Employee BFF Router - REST BFF patterns implementation."""

from typing import Optional, List
from fastapi import APIRouter, Query, Depends, Request, HTTPException
from fastapi.responses import JSONResponse
import asyncio
import httpx
import logging

from app.core.config import settings
from app.utils.field_selector import apply_field_selection
from app.utils.response_builder import ResponseBuilder, ServiceComposer, success_response, add_pagination_meta
from app.services.employee_service import get_employee_service
from app.services.benefits_service import get_benefits_service
from app.middleware.cache import get_cache_key, get_cached_response, set_cached_response

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/me/home")
async def get_employee_home(
    employee_id: str = "EMP001",  # In real app, this would come from JWT
    fields: Optional[str] = Query(None, description="Comma-separated fields to include"),
    request: Request = None
):
    """Employee home dashboard with service composition and field selection."""
    # Check cache first
    cache_key = get_cache_key("employee_home", employee_id, fields)
    cached = await get_cached_response(cache_key)
    if cached:
        logger.info(f"Cache hit for employee home: {employee_id}")
        return cached

    # Compose data from multiple services
    composer = ServiceComposer()

    # Get services
    employee_service = get_employee_service()
    benefits_service = get_benefits_service()

    # Parallel service calls - this is the key advantage
    await asyncio.gather(
        composer.add_service_call("profile", employee_service.get_profile, employee_id),
        composer.add_service_call("benefits", benefits_service.get_employee_benefits, employee_id),
        composer.add_service_call("notifications", employee_service.get_notifications, employee_id, urgent_only=True),
        composer.add_service_call("reviews", employee_service.get_reviews, employee_id),
        return_exceptions=True
    )

    # Build response
    response_data = composer.build()

    # Apply field selection if requested
    if fields:
        if "data" in response_data:
            response_data["data"] = apply_field_selection(response_data["data"], fields)

    # Add metadata
    builder = ResponseBuilder()
    for key, value in response_data.get("data", {}).items():
        builder.add_data(key, value)

    for error in response_data.get("errors", []):
        builder.add_error(error["code"], error["message"], error.get("path"))

    builder.add_metadata("composed_at", "2024-01-15T10:30:00Z")
    builder.add_metadata("services_called", ["employee-service", "benefits-service"])
    builder.add_metadata("cache_ttl", settings.cache_ttl_seconds)

    final_response = builder.build()

    # Cache the response
    await set_cached_response(cache_key, final_response, ttl=settings.cache_ttl_short_seconds)

    return final_response


@router.get("/me/profile")
async def get_employee_profile(
    employee_id: str = "EMP001",
    fields: Optional[str] = Query(None, description="Fields to include (e.g., name,email,department)"),
    request: Request = None
):
    """Employee profile with field selection."""
    # Check cache and ETags
    cache_key = get_cache_key("employee_profile", employee_id, fields)
    cached = await get_cached_response(cache_key)

    if cached:
        # Generate ETag for the cached response
        etag = f'"{hash(str(cached))}"'

        # Check If-None-Match header
        if_none_match = request.headers.get("if-none-match")
        if if_none_match == etag:
            return JSONResponse(status_code=304, content="")

        response = JSONResponse(content=cached)
        response.headers["ETag"] = etag
        response.headers["Cache-Control"] = f"max-age={settings.cache_ttl_seconds}"
        return response

    try:
        employee_service = get_employee_service()

        # Get full profile data
        profile_data = await employee_service.get_profile(employee_id)

        # Apply field selection
        if fields:
            profile_data = apply_field_selection(profile_data, fields)

        response_data = success_response(
            {"profile": profile_data},
            {
                "generated_at": "2024-01-15T10:30:00Z",
                "field_selection_applied": bool(fields),
                "selected_fields": fields.split(",") if fields else None
            }
        )

        # Cache the response
        await set_cached_response(cache_key, response_data, ttl=settings.cache_ttl_seconds)

        # Generate ETag and return with caching headers
        etag = f'"{hash(str(response_data))}"'
        response = JSONResponse(content=response_data)
        response.headers["ETag"] = etag
        response.headers["Cache-Control"] = f"max-age={settings.cache_ttl_seconds}"

        return response

    except Exception as e:
        logger.error(f"Error getting employee profile: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/me/benefits")
async def get_employee_benefits(
    employee_id: str = "EMP001",
    plan_type: Optional[str] = Query(None, description="Filter by plan type"),
    fields: Optional[str] = Query(None, description="Fields to include")
):
    """Employee benefits with filtering and field selection."""
    try:
        benefits_service = get_benefits_service()

        # Get benefits data with filtering at source
        benefits_data = await benefits_service.get_employee_benefits(
            employee_id,
            plan_type=plan_type
        )

        # Apply field selection
        if fields:
            benefits_data = apply_field_selection(benefits_data, fields)

        return success_response(
            {"benefits": benefits_data},
            {
                "filters_applied": {
                    "plan_type": plan_type
                },
                "field_selection": fields
            }
        )

    except Exception as e:
        logger.error(f"Error getting employee benefits: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/batch")
async def get_employees_batch(
    ids: str = Query(..., description="Comma-separated employee IDs"),
    fields: Optional[str] = Query(None, description="Fields to include for each employee")
):
    """Batch employee retrieval."""
    try:
        employee_ids = [id.strip() for id in ids.split(",")]

        if len(employee_ids) > 50:
            raise HTTPException(status_code=400, detail="Too many employee IDs (max 50)")

        employee_service = get_employee_service()

        employees = await employee_service.get_employees_batch(employee_ids)

        # Apply field selection to each employee
        if fields:
            employees = {
                emp_id: apply_field_selection(emp_data, fields)
                for emp_id, emp_data in employees.items()
            }

        return success_response(
            {"employees": employees},
            {
                "batch_size": len(employee_ids),
                "field_selection": fields,
                "requested_ids": employee_ids
            }
        )

    except Exception as e:
        logger.error(f"Error in batch employee retrieval: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/")
async def list_employees(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(20, ge=1, le=100, description="Page size"),
    department: Optional[str] = Query(None, description="Filter by department"),
    search: Optional[str] = Query(None, description="Search in name or email"),
    fields: Optional[str] = Query(None, description="Fields to include"),
    cursor: Optional[str] = Query(None, description="Cursor for pagination")
):
    """List employees with pagination and filtering."""
    try:
        employee_service = get_employee_service()

        # Get employees with filters
        result = await employee_service.list_employees(
            page=page,
            size=size,
            department=department,
            search=search,
            cursor=cursor
        )

        employees = result.get("employees", [])
        total = result.get("total", 0)

        # Apply field selection
        if fields:
            employees = [apply_field_selection(emp, fields) for emp in employees]

        # Build response with pagination metadata
        builder = ResponseBuilder()
        builder.add_data("employees", employees)

        # Add pagination metadata
        add_pagination_meta(builder, page, size, total)

        # Add cursor for next page if available
        if result.get("next_cursor"):
            builder.add_metadata("next_cursor", result["next_cursor"])

        builder.add_metadata("filters", {
            "department": department,
            "search": search
        })

        return builder.build()

    except Exception as e:
        logger.error(f"Error listing employees: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/me/notifications")
async def get_employee_notifications(
    employee_id: str = "EMP001",
    unread_only: bool = Query(False, description="Show only unread notifications"),
    urgent_only: bool = Query(False, description="Show only urgent notifications"),
    limit: int = Query(10, ge=1, le=50, description="Number of notifications to return")
):
    """Employee notifications with filtering."""
    try:
        employee_service = get_employee_service()

        notifications = await employee_service.get_notifications(
            employee_id,
            unread_only=unread_only,
            urgent_only=urgent_only,
            limit=limit
        )

        return success_response(
            {"notifications": notifications},
            {
                "filters": {
                    "unread_only": unread_only,
                    "urgent_only": urgent_only
                },
                "limit": limit,
                "count": len(notifications)
            }
        )

    except Exception as e:
        logger.error(f"Error getting notifications: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# Additional utility endpoints that demonstrate other REST patterns

@router.get("/search")
async def search_employees(
    q: str = Query(..., description="Search query"),
    filters: Optional[str] = Query(None, description="Additional filters as JSON"),
    fields: Optional[str] = Query("name,email,department", description="Fields to return")
):
    """Employee search with filters and field selection."""
    try:
        employee_service = get_employee_service()

        # Parse filters if provided
        import json
        parsed_filters = json.loads(filters) if filters else {}

        results = await employee_service.search_employees(q, parsed_filters)

        # Apply field selection
        if fields:
            results = [apply_field_selection(emp, fields) for emp in results]

        return success_response(
            {"employees": results},
            {
                "query": q,
                "filters": parsed_filters,
                "field_selection": fields,
                "result_count": len(results)
            }
        )

    except Exception as e:
        logger.error(f"Error searching employees: {e}")
        raise HTTPException(status_code=500, detail=str(e))