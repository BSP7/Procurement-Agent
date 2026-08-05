import time
from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel, ValidationError

from app.utils.logger import logger


class BaseTool(ABC):
    name: str
    description: str
    input_schema: type[BaseModel]

    def __init__(self):
        pass

    def run(self, **kwargs) -> dict[str, Any]:
        start_time = time.time()
        try:
            # Validate input
            validated_input = self.input_schema(**kwargs)

            # Execute tool logic
            result = self._execute(**validated_input.model_dump())

            latency = time.time() - start_time
            logger.info(
                f"Tool {self.name} executed successfully",
                extra={"tool_name": self.name, "latency": latency},
            )

            return {"success": True, "result": result, "latency": latency}
        except ValidationError as ve:
            latency = time.time() - start_time
            logger.error(
                f"Validation error in tool {self.name}: {ve}",
                extra={"tool_name": self.name, "latency": latency},
            )
            return {
                "success": False,
                "error": "Input validation failed",
                "details": ve.errors(),
                "latency": latency,
            }
        except Exception as e:
            latency = time.time() - start_time
            logger.error(
                f"Error executing tool {self.name}: {e}",
                extra={"tool_name": self.name, "latency": latency},
            )
            return {"success": False, "error": str(e), "latency": latency}

    @abstractmethod
    def _execute(self, **kwargs) -> Any:
        pass


class EchoToolInput(BaseModel):
    message: str


class EchoTool(BaseTool):
    name = "echo_tool"
    description = "Echoes the input message"
    input_schema = EchoToolInput

    def _execute(self, message: str) -> str:  # type: ignore
        return f"Echo: {message}"


class HealthCheckToolInput(BaseModel):
    pass


class HealthCheckTool(BaseTool):
    name = "health_check_tool"
    description = "Returns system health"
    input_schema = HealthCheckToolInput

    def _execute(self) -> str:  # type: ignore
        return "System is healthy"
