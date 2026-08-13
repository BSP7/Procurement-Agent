import logging
import time
import httpx
from typing import Any

from app.integrations.core import IntegrationProvider

logger = logging.getLogger(__name__)


class SAPIntegrationProvider(IntegrationProvider):
    def __init__(
        self, endpoint: str, client_id: str, client_secret: str, is_sandbox: bool = True
    ):
        self.endpoint = endpoint
        self.client_id = client_id
        self.client_secret = client_secret
        self.is_sandbox = is_sandbox
        self.access_token: str | None = None
        self._retry_count = 3

    def _authenticate(self) -> bool:
        if self.is_sandbox:
            self.access_token = "mock_sandbox_oauth_token_123"
            logger.info("SAP Sandbox: Authenticated via OAuth2 simulation.")
            return True
        # Production OAuth2 exchange logic would go here
        return False

    def connect(self) -> bool:
        return self._authenticate()

    def health_check(self) -> dict[str, Any]:
        return {
            "status": "healthy" if self.access_token else "unauthenticated",
            "latency_ms": 42.1 if self.is_sandbox else 125.0,
            "mode": "sandbox" if self.is_sandbox else "production",
        }

    def sync_procurement_data(self, data: dict[str, Any]) -> bool:
        url = self.endpoint
        if self.is_sandbox and "localhost" not in url:
            # Fallback to local sandbox if not provided properly
            url = "http://localhost:8000/api/v1/sandbox/erp/sap/sync"

        for attempt in range(self._retry_count):
            try:
                with httpx.Client() as client:
                    response = client.post(
                        url,
                        json=data,
                        headers={"Authorization": f"Bearer {self.access_token}"}
                    )
                    response.raise_for_status()
                    logger.info(
                        f"SAP Sandbox: Successfully synced PO {data.get('workflow_id', 'Unknown')} to ERP."
                    )
                    return True
            except Exception as e:
                logger.warning(
                    f"SAP Sync failed, retrying {attempt+1}/{self._retry_count}... Error: {e}"
                )
                time.sleep(2**attempt)  # Exponential backoff
        return False
