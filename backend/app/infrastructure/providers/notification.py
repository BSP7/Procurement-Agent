import abc


class NotificationProvider(abc.ABC):
    @abc.abstractmethod
    def send(self, recipient: str, subject: str, message: str) -> bool:
        pass


class EmailProvider(NotificationProvider):
    def send(self, recipient: str, subject: str, message: str) -> bool:
        # Placeholder for actual email sending logic (e.g. SMTP, SendGrid)
        return True


class SlackProvider(NotificationProvider):
    def send(self, recipient: str, subject: str, message: str) -> bool:
        # Placeholder for actual Slack webhook logic
        return True


class TeamsProvider(NotificationProvider):
    def send(self, recipient: str, subject: str, message: str) -> bool:
        return True


class WebhookProvider(NotificationProvider):
    def send(self, recipient: str, subject: str, message: str) -> bool:
        return True
