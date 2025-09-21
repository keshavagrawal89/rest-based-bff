from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from typing import Optional, List
import logging

from app.database import get_db, engine
from app.models import Employee, Notification, EmployeeReview

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Employee Service",
    description="Employee service with PostgreSQL and SQLAlchemy for BFF demo",
    version="1.0.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup():
    logger.info("Employee service starting up")

@app.on_event("shutdown")
async def shutdown():
    await engine.dispose()
    logger.info("Employee service shutting down")

@app.get("/")
async def root():
    return {"service": "employee-service", "status": "healthy"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.get("/employees/{employee_id}")
async def get_employee(employee_id: str, db: AsyncSession = Depends(get_db)):
    """Get employee profile information"""

    # Query with manager relationship
    stmt = select(Employee).options(selectinload(Employee.manager)).where(
        Employee.employee_id == employee_id,
        Employee.status == "active"
    )

    result = await db.execute(stmt)
    employee = result.scalar_one_or_none()

    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    # Format response
    response = {
        "employee_id": employee.employee_id,
        "name": f"{employee.first_name} {employee.last_name}",
        "email": employee.email,
        "department": employee.department,
        "position": employee.job_title,
        "start_date": employee.hire_date.isoformat() + "Z" if employee.hire_date else None,
        "employment_status": employee.status,
        "phone": employee.phone,
        "address": employee.address,
        "salary": float(employee.salary) if employee.salary else None,
        "manager_name": f"{employee.manager.first_name} {employee.manager.last_name}" if employee.manager else None,
        "emergency_contacts": [
            {
                "name": "Emergency Contact",
                "relationship": "Family",
                "phone": "+1-555-EMERGENCY",
                "email": "emergency@contact.com"
            }
        ]
    }

    return response

@app.get("/employees")
async def list_employees(
    page: int = 1,
    size: int = 20,
    department: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """List employees with pagination"""

    offset = (page - 1) * size

    # Build base filter
    base_filter = [Employee.status == "active"]
    if department:
        base_filter.append(Employee.department == department)

    # Get total count
    count_stmt = select(func.count(Employee.id)).where(*base_filter)
    total_result = await db.execute(count_stmt)
    total = total_result.scalar()

    # Get employees with manager
    stmt = (
        select(Employee)
        .options(selectinload(Employee.manager))
        .where(*base_filter)
        .order_by(Employee.last_name, Employee.first_name)
        .offset(offset)
        .limit(size)
    )

    result = await db.execute(stmt)
    employees = result.scalars().all()

    # Format response
    employee_list = []
    for emp in employees:
        employee_list.append({
            "employee_id": emp.employee_id,
            "name": f"{emp.first_name} {emp.last_name}",
            "email": emp.email,
            "department": emp.department,
            "position": emp.job_title,
            "start_date": emp.hire_date.isoformat() + "Z" if emp.hire_date else None,
            "employment_status": emp.status,
            "phone": emp.phone,
            "manager_name": f"{emp.manager.first_name} {emp.manager.last_name}" if emp.manager else None
        })

    return {
        "employees": employee_list,
        "total": total,
        "page": page,
        "size": size,
        "pages": (total + size - 1) // size
    }

@app.get("/employees/{employee_id}/notifications")
async def get_employee_notifications(
    employee_id: str,
    urgent_only: bool = False,
    db: AsyncSession = Depends(get_db)
):
    """Get employee notifications"""

    # Verify employee exists and get their UUID
    emp_stmt = select(Employee).where(Employee.employee_id == employee_id, Employee.status == "active")
    emp_result = await db.execute(emp_stmt)
    employee = emp_result.scalar_one_or_none()

    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    # Build notification query using UUID
    stmt = select(Notification).where(Notification.employee_id == employee.id)

    if urgent_only:
        stmt = stmt.where(Notification.is_urgent == True)

    stmt = stmt.order_by(Notification.created_at.desc()).limit(50)

    result = await db.execute(stmt)
    notifications = result.scalars().all()

    # Format response
    notification_list = []
    for notif in notifications:
        notification_list.append({
            "id": notif.id,
            "title": notif.title,
            "message": notif.message,
            "urgent": notif.is_urgent,
            "created_at": notif.created_at.isoformat() + "Z" if notif.created_at else None,
            "type": notif.type,
            "is_read": notif.is_read,
            "expires_at": notif.expires_at.isoformat() + "Z" if notif.expires_at else None
        })

    return {"notifications": notification_list}

@app.get("/employees/{employee_id}/reviews")
async def get_employee_reviews(employee_id: str, db: AsyncSession = Depends(get_db)):
    """Get employee performance reviews"""

    # Verify employee exists and get their UUID
    emp_stmt = select(Employee).where(Employee.employee_id == employee_id, Employee.status == "active")
    emp_result = await db.execute(emp_stmt)
    employee = emp_result.scalar_one_or_none()

    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    # Get reviews with reviewer info using UUID
    stmt = (
        select(EmployeeReview)
        .options(selectinload(EmployeeReview.reviewer))
        .where(EmployeeReview.employee_id == employee.id)
        .order_by(EmployeeReview.created_at.desc())
        .limit(10)
    )

    result = await db.execute(stmt)
    reviews = result.scalars().all()

    # Format response
    review_list = []
    for review in reviews:
        review_list.append({
            "review_period": review.review_period,
            "rating": float(review.overall_rating) if review.overall_rating else None,
            "goals_met": review.goals_rating >= 4 if review.goals_rating else None,
            "strengths": review.comments,
            "improvement_areas": review.comments,  # Using comments for both for now
            "next_review_date": None,  # Not in current schema
            "status": review.status,
            "created_at": review.created_at.isoformat() + "Z" if review.created_at else None,
            "reviewer_name": f"{review.reviewer.first_name} {review.reviewer.last_name}" if review.reviewer else None
        })

    response = {"reviews": review_list}

    # Add next review info
    if review_list:
        latest = review_list[0]
        if latest["next_review_date"]:
            response.update({
                "next_review_date": latest["next_review_date"],
                "review_type": "Performance Review",
                "status": "upcoming" if latest["status"] == "approved" else "pending"
            })

        # Add last review summary
        response.update({
            "last_review_date": latest["created_at"],
            "last_review_rating": f"Rating: {latest['rating']}/5.0" if latest["rating"] else "No rating"
        })

    return response

@app.get("/employees/stats/departments")
async def get_department_stats(db: AsyncSession = Depends(get_db)):
    """Get employee statistics by department"""

    stmt = (
        select(
            Employee.department,
            func.count(Employee.id).label("employee_count"),
            func.avg(Employee.salary).label("avg_salary"),
            func.min(Employee.hire_date).label("earliest_hire_date"),
            func.max(Employee.hire_date).label("latest_hire_date")
        )
        .where(Employee.status == "active")
        .group_by(Employee.department)
        .order_by(func.count(Employee.id).desc())
    )

    result = await db.execute(stmt)
    stats = result.all()

    # Format response
    department_stats = []
    for stat in stats:
        department_stats.append({
            "department": stat.department,
            "employee_count": stat.employee_count,
            "avg_salary": float(stat.avg_salary) if stat.avg_salary else None,
            "earliest_hire_date": stat.earliest_hire_date.isoformat() + "Z" if stat.earliest_hire_date else None,
            "latest_hire_date": stat.latest_hire_date.isoformat() + "Z" if stat.latest_hire_date else None
        })

    return {"department_stats": department_stats}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)