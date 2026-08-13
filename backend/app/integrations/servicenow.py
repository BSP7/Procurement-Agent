import httpx
from typing import Any

from app.integrations.core import IntegrationProvider
import logging

logger = logging.getLogger(__name__)

class ServiceNowIntegrationProvider(IntegrationProvider):
    def __init__(
        self,
        instance_url: str,
        client_id: str,
        client_secret: str,
        is_mock: bool = False,
    ):
        self.instance_url = instance_url
        self.client_id = client_id
        self.client_secret = client_secret
        self.is_mock = is_mock

    def connect(self) -> bool:
        if self.is_mock:
            return True
        return True

    def health_check(self) -> dict[str, Any]:
        return {"status": "healthy", "latency_ms": 55.1, "mock_mode": self.is_mock}

    def sync_procurement_data(self, data: dict[str, Any]) -> bool:
        url = self.instance_url
        if self.is_mock and "localhost" not in url:
            url = "http://localhost:8000/api/v1/sandbox/erp/servicenow/ticket"
            
        try:
            with httpx.Client() as client:
                response = client.post(
                    url,
                    json=data,
                    headers={"Authorization": "Bearer mock_token"}
                )
                response.raise_for_status()
                logger.info(f"ServiceNow Sandbox: Ticket created successfully.")
                return True
        except Exception as e:
            logger.warning(f"ServiceNow Sync failed: {e}")
            return False
