from pydantic import BaseModel

from app.tools.base import BaseTool, EchoTool, HealthCheckTool


class FaultyToolInput(BaseModel):
    value: int


class FaultyTool(BaseTool):
    name = "faulty_tool"
    description = "Throws an exception"
    input_schema = FaultyToolInput

    def _execute(self, value: int):  # type: ignore
        raise ValueError("Intentional error")


def test_echo_tool():
    tool = EchoTool()
    result = tool.run(message="Hello")
    assert result["success"] is True
    assert result["result"] == "Echo: Hello"
    assert "latency" in result
    assert result["latency"] >= 0


def test_health_check_tool():
    tool = HealthCheckTool()
    result = tool.run()
    assert result["success"] is True
    assert result["result"] == "System is healthy"


def test_tool_validation_error():
    tool = EchoTool()
    # EchoTool expects 'message' as a string, providing an int (which might coerce) or missing it will cause error
    result = tool.run()  # Missing 'message'
    assert result["success"] is False
    assert result["error"] == "Input validation failed"
    assert "details" in result
    assert "latency" in result


def test_tool_execution_exception():
    tool = FaultyTool()
    result = tool.run(value=10)
    assert result["success"] is False
    assert result["error"] == "Intentional error"
    assert "latency" in result
