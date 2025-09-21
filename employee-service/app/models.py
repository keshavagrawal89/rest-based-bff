"""
SQLAlchemy models for the employee service.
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
    phone = Column(String(20))
    department = Column(String(100))
    job_title = Column(String(200), nullable=False)
    hire_date = Column(Date, nullable=False)
    salary = Column(DECIMAL(10, 2))
    manager_id = Column(UUID(as_uuid=True), ForeignKey("employees.id"))
    address = Column(Text)
    status = Column(String(20), default="active")
    created_at = Column(TIMESTAMP)
    updated_at = Column(TIMESTAMP)

    # Relationships
    manager = relationship("Employee", remote_side=[id])
    notifications = relationship("Notification", back_populates="employee")
    reviews = relationship("EmployeeReview", back_populates="employee", foreign_keys="EmployeeReview.employee_id")

class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True)
    employee_id = Column(UUID(as_uuid=True), ForeignKey("employees.id"), nullable=False)
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    type = Column(String(50), nullable=False)
    is_urgent = Column(Boolean, default=False)
    is_read = Column(Boolean, default=False)
    expires_at = Column(TIMESTAMP)
    created_at = Column(TIMESTAMP)

    # Relationships
    employee = relationship("Employee", back_populates="notifications")

class EmployeeReview(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True)
    employee_id = Column(UUID(as_uuid=True), ForeignKey("employees.id"), nullable=False)
    reviewer_id = Column(UUID(as_uuid=True), ForeignKey("employees.id"), nullable=False)
    review_period = Column(String(20), nullable=False)
    overall_rating = Column(Integer)
    goals_rating = Column(Integer)
    comments = Column(Text)
    status = Column(String(20), default="draft")
    created_at = Column(TIMESTAMP)

    # Relationships
    employee = relationship("Employee", back_populates="reviews", foreign_keys=[employee_id])
    reviewer = relationship("Employee", foreign_keys=[reviewer_id])