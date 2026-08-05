from typing import Any


class AgentValidationMixin:
    def validate_input(self, state: dict[str, Any]) -> None:
        pass  # Override if needed

    def validate_output(self, state: dict[str, Any]) -> None:
        pass  # Override if needed
