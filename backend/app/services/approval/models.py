from typing import List, Optional, Dict
from pydantic import BaseModel, Field
from datetime import datetime

class ApprovalDecision(BaseModel):
    approver: str
    status: str # APPROVED, REJECTED, REQUESTED_CHANGES
    notes: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class ApprovalStage(BaseModel):
    stage_name: str
    approvers: List[str]
    is_parallel: bool = False
    decisions: List[ApprovalDecision] = Field(default_factory=list)
    status: str = "PENDING" # PENDING, IN_PROGRESS, APPROVED, REJECTED

class ApprovalChain(BaseModel):
    workflow_id: str
    stages: List[ApprovalStage] = Field(default_factory=list)
    current_stage_index: int = 0
    status: str = "PENDING"
