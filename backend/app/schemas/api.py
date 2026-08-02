from datetime import datetime
from typing import Any

from pydantic import BaseModel


class WorkflowStartRequest(BaseModel):
    request: str


class WorkflowResponse(BaseModel):
    id: str
    status: str
    request: str
    current_agent: str | None = None
    created_at: datetime
    updated_at: datetime


class EventResponse(BaseModel):
    id: int
    event_type: str
    payload: dict[str, Any]
    timestamp: datetime
