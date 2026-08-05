from datetime import datetime

from pydantic import BaseModel, Field


class ApprovalDecision(BaseModel):
    approver: str
    status: str  # APPROVED, REJECTED, REQUESTED_CHANGES
    notes: str | None = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ApprovalStage(BaseModel):
    stage_name: str
    approvers: list[str]
    is_parallel: bool = False
    decisions: list[ApprovalDecision] = Field(default_factory=list)
    status: str = "PENDING"  # PENDING, IN_PROGRESS, APPROVED, REJECTED


class ApprovalChain(BaseModel):
    workflow_id: str
    stages: list[ApprovalStage] = Field(default_factory=list)
    current_stage_index: int = 0
    status: str = "PENDING"
