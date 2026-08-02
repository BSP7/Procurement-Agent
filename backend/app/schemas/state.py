from typing import Any

from typing_extensions import TypedDict


class ProcurementWorkflowState(TypedDict, total=False):
    workflow_id: str
    request: str
    planner_output: dict[str, Any]
    execution_plan: list[str]
    requirement: dict[str, Any]
    vendor_shortlist: list[dict[str, Any]]
    negotiation_result: dict[str, Any]
    purchase_order: dict[str, Any]
    current_agent: str
    workflow_status: str
    execution_history: list[dict[str, Any]]
    events: list[dict[str, Any]]
    errors: list[str]
    timestamps: dict[str, str]
