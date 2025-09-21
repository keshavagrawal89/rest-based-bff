"""
SQLAlchemy models for the benefits service.
"""

from sqlalchemy import Column, String, DECIMAL, Date, TIMESTAMP, Integer, Boolean, Text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
import uuid

Base = declarative_base()

class Employee(Base):
    __tablename__ = "employees"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    employee_id = Column(String(20), unique=True, nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    department = Column(String(100), nullable=False)
    job_title = Column(String(200), nullable=False)
    hire_date = Column(Date, nullable=False)
    manager_id = Column(UUID(as_uuid=True), ForeignKey("employees.id"))
    salary = Column(DECIMAL(10, 2))
    phone = Column(String(20))
    address = Column(Text)
    status = Column(String(20), default="active")
    created_at = Column(TIMESTAMP)
    updated_at = Column(TIMESTAMP)

class BenefitPlan(Base):
    __tablename__ = "benefit_plans"

    id = Column(Integer, primary_key=True)
    plan_name = Column(String(100), nullable=False)
    plan_type = Column(String(50), nullable=False)
    provider = Column(String(100), nullable=False)
    premium_monthly = Column(DECIMAL(8, 2), nullable=False)
    deductible = Column(DECIMAL(8, 2))
    max_coverage = Column(DECIMAL(10, 2))
    description = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(TIMESTAMP)

    # Relationships
    enrollments = relationship("EmployeeBenefit", back_populates="plan")

class EmployeeBenefit(Base):
    __tablename__ = "employee_benefits"

    id = Column(Integer, primary_key=True)
    employee_id = Column(UUID(as_uuid=True), ForeignKey("employees.id"), nullable=False)
    plan_id = Column(Integer, ForeignKey("benefit_plans.id"), nullable=False)
    enrollment_date = Column(Date, nullable=False)
    status = Column(String(20), default="active")
    employee_contribution = Column(DECIMAL(8, 2))
    employer_contribution = Column(DECIMAL(8, 2))
    dependent_count = Column(Integer, default=0)
    created_at = Column(TIMESTAMP)

    # Relationships
    employee = relationship("Employee")
    plan = relationship("BenefitPlan", back_populates="enrollments")
    claims = relationship("BenefitClaim", back_populates="employee_benefit")

class BenefitClaim(Base):
    __tablename__ = "benefit_claims"

    id = Column(Integer, primary_key=True)
    employee_benefit_id = Column(Integer, ForeignKey("employee_benefits.id"), nullable=False)
    claim_date = Column(Date, nullable=False)
    claim_amount = Column(DECIMAL(10, 2), nullable=False)
    claim_type = Column(String(50), nullable=False)
    provider_name = Column(String(200))
    status = Column(String(20), default="pending")
    processed_date = Column(Date)
    description = Column(Text)
    created_at = Column(TIMESTAMP)

    # Relationships
    employee_benefit = relationship("EmployeeBenefit", back_populates="claims")