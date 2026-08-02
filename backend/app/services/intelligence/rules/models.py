from typing import Any, Dict, List
from pydantic import BaseModel, Field

class Rule(BaseModel):
    rule_id: str
    description: str
    parameters: Dict[str, Any] = Field(default_factory=dict)

class RuleSet(BaseModel):
    category: str
    rules: List[Rule] = Field(default_factory=list)
