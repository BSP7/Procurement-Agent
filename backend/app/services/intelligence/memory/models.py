from datetime import datetime
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field

class MemoryEntry(BaseModel):
    workflow_id: str
    entry_type: str  # e.g., 'workflow_summary', 'vendor_history', 'policy_outcome', 'risk_assessment'
    payload: Dict[str, Any]
    created_at: datetime = Field(default_factory=datetime.utcnow)
