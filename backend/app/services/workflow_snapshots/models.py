from typing import Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime

class WorkflowSnapshot(BaseModel):
    workflow_id: str
    checkpoint_name: str
    state_payload: Dict[str, Any]
    created_at: datetime = Field(default_factory=datetime.utcnow)
    version: int = 1
