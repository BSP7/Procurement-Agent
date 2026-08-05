class ProcurementException(Exception):
    """Base exception for the application."""

    def __init__(self, message: str, status_code: int = 500):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


class ValidationException(ProcurementException):
    def __init__(self, message: str):
        super().__init__(message, status_code=400)


class WorkflowException(ProcurementException):
    def __init__(self, message: str):
        super().__init__(message, status_code=500)


class ToolException(ProcurementException):
    def __init__(self, message: str):
        super().__init__(message, status_code=500)


class AgentException(ProcurementException):
    def __init__(self, agent_name: str, message: str):
        super().__init__(f"Agent {agent_name} failed: {message}", status_code=500)


class RepositoryException(ProcurementException):
    def __init__(self, message: str):
        super().__init__(message, status_code=500)


class PolicyViolationException(ProcurementException):
    """Placeholder for Phase 3 Policy Engine violations"""

    def __init__(self, message: str):
        super().__init__(message, status_code=403)
