from typing import Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime

class AuditEvent(BaseModel):
    event_id: str
    workflow_id: str
    actor: str # AI Agent, User, System
    action: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    payload: Dict[str, Any] = Field(default_factory=dict)
