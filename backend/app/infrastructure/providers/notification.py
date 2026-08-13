import abc
import httpx
from app.core.config import settings
from app.utils.logger import logger

class NotificationProvider(abc.ABC):
    @abc.abstractmethod
    def send(self, recipient: str, subject: str, message: str) -> bool:
        pass


class MockProvider(NotificationProvider):
    def send(self, recipient: str, subject: str, message: str) -> bool:
        logger.info(f"[MOCK EMAIL] To: {recipient}, Subject: {subject}, Body: {message}")
        return True


class BrevoProvider(NotificationProvider):
    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or settings.BREVO_API_KEY
        self.base_url = "https://api.brevo.com/v3/smtp/email"

    def send(self, recipient: str, subject: str, message: str) -> bool:
        if not self.api_key:
            logger.warning("No BREVO_API_KEY configured. Falling back to MockProvider.")
            return MockProvider().send(recipient, subject, message)

        try:
            with httpx.Client() as client:
                response = client.post(
                    self.base_url,
                    headers={
                        "api-key": self.api_key,
                        "accept": "application/json",
                        "content-type": "application/json"
                    },
                    json={
                        "sender": {"name": "Procurement Agent", "email": "procurement@agent.local"},
                        "to": [{"email": recipient}],
                        "subject": subject,
                        "htmlContent": f"<html><body><p>{message}</p></body></html>"
                    },
                    timeout=10.0
                )
                response.raise_for_status()
                return True
        except Exception as e:
            logger.error(f"Brevo email failed: {e}")
            return False

# Legacy aliases for testing if needed
EmailProvider = MockProvider
SlackProvider = MockProvider
TeamsProvider = MockProvider
WebhookProvider = MockProvider
