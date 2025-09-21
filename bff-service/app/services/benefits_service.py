"""
Benefits Service Client - Handles communication with the benefits microservice.
"""

import httpx
import asyncio
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)


class BenefitsService:
    """Client for the Benefits microservice."""

    def __init__(self, base_url: str = "http://benefits-service:8000"):
        self.base_url = base_url
        self.timeout = 10.0

    async def get_employee_benefits(self, employee_id: str, plan_type: Optional[str] = None) -> Dict[str, Any]:
        """Get benefits information for an employee."""
        try:
            params = {}
            if plan_type:
                params["plan_type"] = plan_type

            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(f"{self.base_url}/employees/{employee_id}/benefits", params=params)
                response.raise_for_status()
                return response.json()

        except httpx.TimeoutException:
            logger.error(f"Timeout getting benefits for employee {employee_id}")
            raise TimeoutError(f"Benefits service timeout")
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                logger.error(f"Benefits for employee {employee_id} not found")
                raise ValueError(f"Benefits not found for employee")
            logger.error(f"HTTP error getting benefits for employee {employee_id}: {e}")
            raise Exception(f"Benefits service error: {e.response.status_code}")
        except Exception as e:
            logger.error(f"Error getting benefits for employee {employee_id}: {e}")
            raise

    async def get_available_plans(self) -> List[Dict[str, Any]]:
        """Get list of available benefit plans."""
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(f"{self.base_url}/plans")
                response.raise_for_status()
                data = response.json()
                return data.get("plans", [])

        except httpx.TimeoutException:
            logger.error(f"Timeout getting available plans")
            raise TimeoutError(f"Benefits service timeout")
        except Exception as e:
            logger.error(f"Error getting available plans: {e}")
            raise


def get_benefits_service() -> BenefitsService:
    """Factory function to get benefits service instance."""
    return BenefitsService()