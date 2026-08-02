from typing import Optional, Dict
from pydantic import BaseModel
from datetime import datetime, timedelta

class EscalationPolicy(BaseModel):
    policy_id: str
    timeout_hours: int
    escalate_to: str
    requires_notification: bool = True

class DelegationRule(BaseModel):
    original_approver: str
    delegated_approver: str
    start_date: datetime
    end_date: datetime

class SLAStatus(BaseModel):
    workflow_id: str
    stage_name: str
    deadline: datetime
    is_breached: bool = False
