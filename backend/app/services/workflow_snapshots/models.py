from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class WorkflowSnapshot(BaseModel):
    workflow_id: str
    checkpoint_name: str
    state_payload: dict[str, Any]
    created_at: datetime = Field(default_factory=datetime.utcnow)
    version: int = 1
