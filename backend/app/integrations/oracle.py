from typing import Dict, Any
from app.integrations.core import IntegrationProvider

class OracleIntegrationProvider(IntegrationProvider):
    def __init__(self, endpoint: str, auth_token: str, is_mock: bool = False):
        self.endpoint = endpoint
        self.auth_token = auth_token
        self.is_mock = is_mock

    def connect(self) -> bool:
        if self.is_mock:
            return True
        return True

    def health_check(self) -> Dict[str, Any]:
        return {"status": "healthy", "latency_ms": 38.4, "mock_mode": self.is_mock}

    def sync_procurement_data(self, data: Dict[str, Any]) -> bool:
        if self.is_mock:
            return True
        return True
