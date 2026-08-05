from typing import Any

from pydantic import BaseModel, Field


class Rule(BaseModel):
    rule_id: str
    description: str
    parameters: dict[str, Any] = Field(default_factory=dict)


class RuleSet(BaseModel):
    category: str
    rules: list[Rule] = Field(default_factory=list)
