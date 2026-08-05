from pydantic import BaseModel, Field


class GovernanceRule(BaseModel):
    rule_id: str
    department: str
    max_budget: float
    requires_executive_approval: bool
    allowed_cost_centers: list[str]


class GovernanceContext(BaseModel):
    workflow_id: str
    department: str
    total_cost: float
    cost_center: str


class GovernanceDecision(BaseModel):
    is_compliant: bool
    required_approvers: list[str] = Field(default_factory=list)
    escalation_path: str | None = None
    violations: list[str] = Field(default_factory=list)
