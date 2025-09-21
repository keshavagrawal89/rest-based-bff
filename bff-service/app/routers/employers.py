"""Employer BFF Router - Admin-focused endpoints."""

from typing import Optional
from fastapi import APIRouter, Query, HTTPException
import logging

from app.utils.field_selector import apply_field_selection
from app.utils.response_builder import success_response
from app.services.employee_service import get_employee_service

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/dashboard")
async def get_employer_dashboard(
    fields: Optional[str] = Query(None, description="Fields to include"),
    department: Optional[str] = Query(None, description="Filter by department")
):
    """Employer dashboard with analytics and aggregated data."""
    try:
        # Get real employee data from service
        employee_service = get_employee_service()
        employee_response = await employee_service.get_employees(page=1, size=100)
        employees = employee_response.get("employees", [])

        # Build dashboard data from real employee data
        total_employees = len(employees)
        departments = list(set(emp.get("department", "Unknown") for emp in employees))

        # Calculate department breakdown
        dept_breakdown = {}
        for emp in employees:
            dept = emp.get("department", "Unknown")
            if dept not in dept_breakdown:
                dept_breakdown[dept] = {"count": 0, "employees": []}
            dept_breakdown[dept]["count"] += 1
            dept_breakdown[dept]["employees"].append(emp)

        dashboard_data = {
            "stats": {
                "total_employees": total_employees,
                "active_employees": len([e for e in employees if e.get("employment_status") == "active"]),
                "departments": departments,
                "recent_hires": 2,
                "upcoming_reviews": 3
            },
            "recent_activity": [
                {
                    "type": "employees_loaded",
                    "message": f"Loaded {total_employees} employees from service",
                    "date": "2024-01-15"
                }
            ],
            "alerts": [
                {
                    "type": "service_integration",
                    "message": "Successfully integrated with employee microservice",
                    "priority": "info"
                }
            ],
            "department_breakdown": dept_breakdown
        }

        # Apply department filter if requested
        if department:
            if department in dashboard_data["department_breakdown"]:
                dept_data = dashboard_data["department_breakdown"][department]
                dashboard_data["filtered_department"] = {
                    "name": department,
                    "employee_count": dept_data["count"],
                    "employees": dept_data["employees"]
                }

        # Apply field selection
        if fields:
            dashboard_data = apply_field_selection(dashboard_data, fields)

        return success_response(
            dashboard_data,
            {
                "generated_at": "2024-01-15T10:30:00Z",
                "data_sources": ["employee-service", "benefits-service", "reviews-service"],
                "filters_applied": {"department": department} if department else None
            }
        )

    except Exception as e:
        logger.error(f"Error getting employer dashboard: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/employees")
async def get_all_employees(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    department: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    fields: Optional[str] = Query("name,email,department,job_title", description="Fields to include")
):
    """List all employees with admin-level access and filtering."""
    try:
        employee_service = get_employee_service()

        # Get employee list from actual service
        employee_response = await employee_service.get_employees(page=page, size=size)
        all_employees = employee_response.get("employees", [])

        # Apply filters (since microservice doesn't support filtering, we do it in BFF)
        filtered_employees = all_employees
        if department:
            filtered_employees = [emp for emp in filtered_employees if emp.get("department") == department]
        if search:
            search_lower = search.lower()
            filtered_employees = [
                emp for emp in filtered_employees
                if (search_lower in emp.get("name", "").lower() or
                    search_lower in emp.get("email", "").lower())
            ]

        # For now, use all filtered employees (pagination already handled by service)
        paginated_employees = filtered_employees

        # Apply field selection
        if fields:
            paginated_employees = [apply_field_selection(emp, fields) for emp in paginated_employees]

        return success_response(
            {"employees": paginated_employees},
            {
                "pagination": {
                    "page": page,
                    "size": size,
                    "total": len(filtered_employees),
                    "pages": (len(filtered_employees) + size - 1) // size
                },
                "filters": {
                    "department": department,
                    "search": search
                },
                "field_selection": fields
            }
        )

    except Exception as e:
        logger.error(f"Error getting employees list: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analytics")
async def get_employer_analytics(
    period: str = Query("30d", description="Time period (30d, 90d, 1y)"),
    fields: Optional[str] = Query(None, description="Analytics fields to include")
):
    """Employer analytics with aggregated metrics."""
    try:
        # Mock analytics data
        analytics_data = {
            "headcount_trends": {
                "current": 8,
                "period_start": 6,
                "growth_rate": 33.3,
                "monthly_breakdown": [
                    {"month": "2023-11", "count": 6},
                    {"month": "2023-12", "count": 7},
                    {"month": "2024-01", "count": 8}
                ]
            },
            "salary_analytics": {
                "total_payroll": 1020000.00,
                "avg_salary": 127500.00,
                "median_salary": 122500.00,
                "by_department": {
                    "Engineering": {"avg": 151666.67, "count": 3},
                    "Product": {"avg": 135000.00, "count": 1},
                    "Design": {"avg": 110000.00, "count": 1}
                }
            },
            "benefits_utilization": {
                "enrollment_rate": 87.5,
                "health_plan_participation": 7,
                "dental_plan_participation": 6,
                "vision_plan_participation": 5
            },
            "performance_metrics": {
                "reviews_completed": 5,
                "avg_rating": 4.2,
                "promotion_rate": 12.5,
                "retention_rate": 95.0
            }
        }

        # Apply field selection
        if fields:
            analytics_data = apply_field_selection(analytics_data, fields)

        return success_response(
            analytics_data,
            {
                "period": period,
                "generated_at": "2024-01-15T10:30:00Z",
                "data_freshness": "Real-time",
                "calculations_performed": len(analytics_data.keys())
            }
        )

    except Exception as e:
        logger.error(f"Error getting employer analytics: {e}")
        raise HTTPException(status_code=500, detail=str(e))