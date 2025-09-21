from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from typing import Optional, List
import logging

from app.database import get_db, engine
from app.models import Employee, BenefitPlan, EmployeeBenefit, BenefitClaim

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Benefits Service",
    description="Benefits service with PostgreSQL and SQLAlchemy for BFF demo",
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
    logger.info("Benefits service starting up")

@app.on_event("shutdown")
async def shutdown():
    await engine.dispose()
    logger.info("Benefits service shutting down")

@app.get("/")
async def root():
    return {"service": "benefits-service", "status": "healthy"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

@app.get("/employees/{employee_id}/benefits")
async def get_employee_benefits(
    employee_id: str,
    plan_type: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """Get employee benefits enrollment information"""

    # Verify employee exists and get their UUID
    emp_stmt = select(Employee).where(Employee.employee_id == employee_id, Employee.status == "active")
    emp_result = await db.execute(emp_stmt)
    employee = emp_result.scalar_one_or_none()

    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    # Get employee benefits with plan details using UUID
    stmt = (
        select(EmployeeBenefit)
        .options(selectinload(EmployeeBenefit.plan))
        .where(EmployeeBenefit.employee_id == employee.id, EmployeeBenefit.status == "active")
    )

    # Apply plan_type filter if provided
    if plan_type:
        stmt = stmt.where(EmployeeBenefit.plan.has(BenefitPlan.plan_type == plan_type))

    stmt = stmt.order_by(EmployeeBenefit.plan_id)

    result = await db.execute(stmt)
    benefits = result.scalars().all()

    if not benefits:
        # Employee exists but has no benefits
        return {
            "employee_id": employee_id,
            "total_monthly_cost": 0.0,
            "company_contribution": 0.0,
            "employee_contribution": 0.0,
            "active_plans_count": 0,
            "plans": []
        }

    # Calculate summary
    total_monthly_cost = sum((b.employee_contribution or 0) + (b.employer_contribution or 0) for b in benefits)
    company_contribution = sum(b.employer_contribution or 0 for b in benefits)
    employee_contribution = sum(b.employee_contribution or 0 for b in benefits)

    # Format plans
    plans = []
    for benefit in benefits:
        plan = {
            "plan_id": benefit.plan.id,
            "plan_name": benefit.plan.plan_name,
            "plan_type": benefit.plan.plan_type,
            "carrier": benefit.plan.provider,
            "monthly_contribution": float(benefit.employee_contribution) if benefit.employee_contribution else 0.0,
            "coverage_level": "family" if benefit.dependent_count > 0 else "individual",
            "enrollment_status": benefit.status,
            "enrollment_date": benefit.enrollment_date.isoformat() + "Z" if benefit.enrollment_date else None,
            "dependent_count": benefit.dependent_count,
            "employer_contribution": float(benefit.employer_contribution) if benefit.employer_contribution else 0.0,
            "description": benefit.plan.description
        }
        plans.append(plan)

    return {
        "employee_id": employee_id,
        "total_monthly_cost": float(total_monthly_cost),
        "company_contribution": float(company_contribution),
        "employee_contribution": float(employee_contribution),
        "active_plans_count": len(benefits),
        "plans": plans
    }

@app.get("/plans")
async def list_available_plans(plan_type: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    """List all available benefit plans"""

    stmt = select(BenefitPlan).where(BenefitPlan.is_active == True)

    if plan_type:
        stmt = stmt.where(BenefitPlan.plan_type == plan_type)

    stmt = stmt.order_by(BenefitPlan.plan_type, BenefitPlan.plan_name)

    result = await db.execute(stmt)
    plans = result.scalars().all()

    # Format response
    plan_list = []
    for plan in plans:
        plan_list.append({
            "plan_id": plan.id,
            "plan_name": plan.plan_name,
            "plan_type": plan.plan_type,
            "carrier": plan.provider,
            "monthly_cost": float(plan.premium_monthly) if plan.premium_monthly else 0.0,
            "description": plan.description,
            "deductible": float(plan.deductible) if plan.deductible else None,
            "max_coverage": float(plan.max_coverage) if plan.max_coverage else None,
            "is_active": plan.is_active
        })

    return {"plans": plan_list}

@app.get("/employees/{employee_id}/claims")
async def get_employee_claims(employee_id: str, limit: int = 10, db: AsyncSession = Depends(get_db)):
    """Get employee benefit claims"""

    # Verify employee exists and get their UUID
    emp_stmt = select(Employee).where(Employee.employee_id == employee_id, Employee.status == "active")
    emp_result = await db.execute(emp_stmt)
    employee = emp_result.scalar_one_or_none()

    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    # Get claims with benefit and plan info using UUID
    stmt = (
        select(BenefitClaim)
        .options(
            selectinload(BenefitClaim.employee_benefit).selectinload(EmployeeBenefit.plan)
        )
        .join(EmployeeBenefit)
        .where(EmployeeBenefit.employee_id == employee.id)
        .order_by(BenefitClaim.claim_date.desc())
        .limit(limit)
    )

    result = await db.execute(stmt)
    claims = result.scalars().all()

    # Format response
    claim_list = []
    for claim in claims:
        claim_list.append({
            "claim_id": claim.id,
            "claim_date": claim.claim_date.isoformat() + "Z" if claim.claim_date else None,
            "claim_amount": float(claim.claim_amount) if claim.claim_amount else 0.0,
            "claim_type": claim.claim_type,
            "provider_name": claim.provider_name,
            "status": claim.status,
            "processed_date": claim.processed_date.isoformat() + "Z" if claim.processed_date else None,
            "description": claim.description,
            "plan_name": claim.employee_benefit.plan.plan_name if claim.employee_benefit.plan else None,
            "plan_type": claim.employee_benefit.plan.plan_type if claim.employee_benefit.plan else None
        })

    return {"claims": claim_list}

@app.get("/benefits/stats/enrollment")
async def get_enrollment_stats(db: AsyncSession = Depends(get_db)):
    """Get benefit enrollment statistics"""

    stmt = (
        select(
            BenefitPlan.plan_type,
            BenefitPlan.plan_name,
            func.count(EmployeeBenefit.id).label("enrolled_count"),
            func.avg(EmployeeBenefit.employee_contribution + EmployeeBenefit.employer_contribution).label("avg_monthly_cost"),
            func.sum(EmployeeBenefit.employee_contribution + EmployeeBenefit.employer_contribution).label("total_monthly_cost")
        )
        .select_from(BenefitPlan)
        .outerjoin(EmployeeBenefit, (BenefitPlan.id == EmployeeBenefit.plan_id) & (EmployeeBenefit.status == "active"))
        .where(BenefitPlan.is_active == True)
        .group_by(BenefitPlan.id, BenefitPlan.plan_type, BenefitPlan.plan_name)
        .order_by(BenefitPlan.plan_type, func.count(EmployeeBenefit.id).desc())
    )

    result = await db.execute(stmt)
    stats = result.all()

    # Format response
    enrollment_stats = []
    for stat in stats:
        enrollment_stats.append({
            "plan_type": stat.plan_type,
            "plan_name": stat.plan_name,
            "enrolled_count": stat.enrolled_count,
            "avg_monthly_cost": float(stat.avg_monthly_cost) if stat.avg_monthly_cost else 0.0,
            "total_monthly_cost": float(stat.total_monthly_cost) if stat.total_monthly_cost else 0.0
        })

    return {"enrollment_stats": enrollment_stats}

@app.get("/benefits/stats/claims")
async def get_claims_stats(db: AsyncSession = Depends(get_db)):
    """Get benefit claims statistics"""

    stmt = (
        select(
            BenefitPlan.plan_type,
            func.count(BenefitClaim.id).label("total_claims"),
            func.sum(BenefitClaim.claim_amount).label("total_claim_amount"),
            func.avg(BenefitClaim.claim_amount).label("avg_claim_amount"),
            func.count().filter(BenefitClaim.status == "paid").label("paid_claims"),
            func.count().filter(BenefitClaim.status == "pending").label("pending_claims")
        )
        .select_from(BenefitClaim)
        .join(EmployeeBenefit)
        .join(BenefitPlan)
        .where(BenefitClaim.claim_date >= func.current_date() - func.interval('90 days'))
        .group_by(BenefitPlan.plan_type)
        .order_by(func.sum(BenefitClaim.claim_amount).desc())
    )

    result = await db.execute(stmt)
    stats = result.all()

    # Format response
    claims_stats = []
    for stat in stats:
        claims_stats.append({
            "plan_type": stat.plan_type,
            "total_claims": stat.total_claims,
            "total_claim_amount": float(stat.total_claim_amount) if stat.total_claim_amount else 0.0,
            "avg_claim_amount": float(stat.avg_claim_amount) if stat.avg_claim_amount else 0.0,
            "paid_claims": stat.paid_claims,
            "pending_claims": stat.pending_claims
        })

    return {"claims_stats": claims_stats}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)