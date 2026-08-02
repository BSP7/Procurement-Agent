from typing import Dict, Any, List
from pydantic import BaseModel, Field

class ProcurementKPIs(BaseModel):
    total_procurement_value: float = 0.0
    average_procurement_cost: float = 0.0
    total_savings: float = 0.0
    negotiation_success_rate: float = 0.0
    vendor_success_rate: float = 0.0
    workflow_success_rate: float = 0.0
    human_intervention_rate: float = 0.0
    ai_automation_rate: float = 0.0
    average_approval_time_hours: float = 0.0
    average_workflow_duration_hours: float = 0.0
    reflection_frequency: float = 0.0
    retry_frequency: float = 0.0
    cost_per_workflow: float = 0.0
    token_consumption: int = 0
    sla_compliance_rate: float = 0.0
