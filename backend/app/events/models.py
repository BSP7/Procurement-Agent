from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class BaseEvent(BaseModel):
    event_id: str
    workflow_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    payload: dict[str, Any] = Field(default_factory=dict)


class WorkflowEvent(BaseEvent):
    event_name: str  # From EventName enum


class AgentEvent(BaseEvent):
    event_name: str
    agent_name: str
    execution_id: str


class ToolEvent(AgentEvent):
    tool_name: str
    latency: float | None = None
