"""
Employee Service Client - Handles communication with the employee microservice.
"""

import httpx
import asyncio
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class EmployeeService:
    """Client for the Employee microservice."""

    def __init__(self, base_url: str = "http://employee-service:8000"):
        self.base_url = base_url
        self.timeout = 10.0

    async def get_profile(self, employee_id: str) -> Dict[str, Any]:
        """Get employee profile information."""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(f"{self.base_url}/employees/{employee_id}")
                response.raise_for_status()
                return response.json()

        except httpx.TimeoutException:
            logger.error(f"Timeout getting profile for employee {employee_id}")
            raise TimeoutError(f"Employee service timeout")
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                logger.error(f"Employee {employee_id} not found")
                raise ValueError(f"Employee not found")
            logger.error(f"HTTP error getting profile for employee {employee_id}: {e}")
            raise Exception(f"Employee service error: {e.response.status_code}")
        except Exception as e:
            logger.error(f"Error getting profile for employee {employee_id}: {e}")
            raise

    async def get_employees(self, page: int = 1, size: int = 20, department: Optional[str] = None) -> Dict[str, Any]:
        """Get list of employees."""
        try:
            params = {"page": page, "size": size}
            if department:
                params["department"] = department

            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(f"{self.base_url}/employees", params=params)
                response.raise_for_status()
                return response.json()

        except httpx.TimeoutException:
            logger.error(f"Timeout getting employees list")
            raise TimeoutError(f"Employee service timeout")
        except Exception as e:
            logger.error(f"Error getting employees list: {e}")
            raise

    async def get_notifications(self, employee_id: str, urgent_only: bool = False) -> List[Dict[str, Any]]:
        """Get notifications for employee from microservice."""
        try:
            params = {"urgent_only": urgent_only}

            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(
                    f"{self.base_url}/employees/{employee_id}/notifications",
                    params=params
                )
                response.raise_for_status()
                data = response.json()
                return data.get("notifications", [])

        except httpx.TimeoutException:
            logger.error(f"Timeout getting notifications for employee {employee_id}")
            raise TimeoutError(f"Employee service timeout")
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                logger.error(f"Employee {employee_id} not found for notifications")
                raise ValueError(f"Employee not found")
            logger.error(f"HTTP error getting notifications for employee {employee_id}: {e}")
            raise Exception(f"Employee service error: {e.response.status_code}")
        except Exception as e:
            logger.error(f"Error getting notifications for employee {employee_id}: {e}")
            raise

    async def get_reviews(self, employee_id: str) -> Dict[str, Any]:
        """Get review information for employee from microservice."""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(f"{self.base_url}/employees/{employee_id}/reviews")
                response.raise_for_status()
                return response.json()

        except httpx.TimeoutException:
            logger.error(f"Timeout getting reviews for employee {employee_id}")
            raise TimeoutError(f"Employee service timeout")
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                logger.error(f"Employee {employee_id} not found for reviews")
                raise ValueError(f"Employee not found")
            logger.error(f"HTTP error getting reviews for employee {employee_id}: {e}")
            raise Exception(f"Employee service error: {e.response.status_code}")
        except Exception as e:
            logger.error(f"Error getting reviews for employee {employee_id}: {e}")
            raise


def get_employee_service() -> EmployeeService:
    """Factory function to get employee service instance."""
    return EmployeeService()