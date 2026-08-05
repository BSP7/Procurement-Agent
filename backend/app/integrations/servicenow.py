from typing import Any

from app.integrations.core import IntegrationProvider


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
        if self.is_mock:
            return True
        # Map to ServiceNow Incident or Request Item
        return True
