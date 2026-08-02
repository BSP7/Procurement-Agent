from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

class ComplianceRule(BaseModel):
    rule_id: str
    description: str
    check_type: str # BUDGET, VENDOR, REGULATORY
    threshold: Optional[float] = None

class ComplianceResult(BaseModel):
    is_compliant: bool
    violations: List[str] = Field(default_factory=list)
    passed_checks: List[str] = Field(default_factory=list)
    report_summary: str = ""
