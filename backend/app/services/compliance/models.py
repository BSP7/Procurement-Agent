from pydantic import BaseModel, Field


class ComplianceRule(BaseModel):
    rule_id: str
    description: str
    check_type: str  # BUDGET, VENDOR, REGULATORY
    threshold: float | None = None


class ComplianceResult(BaseModel):
    is_compliant: bool
    violations: list[str] = Field(default_factory=list)
    passed_checks: list[str] = Field(default_factory=list)
    report_summary: str = ""
