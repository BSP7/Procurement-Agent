from enum import Enum


class WorkflowStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    APPROVAL_REQUESTED = "approval_requested"
    COMPLETED = "completed"
    FAILED = "failed"


class ApprovalState(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class AgentName(str, Enum):
    PLANNER = "planner"
    SUPERVISOR = "supervisor"
    REQUIREMENT = "requirement"
    VENDOR = "vendor"
    NEGOTIATION = "negotiation"
    PURCHASE_ORDER = "purchase_order"
    REFLECTION = "reflection"


class EventName(str, Enum):
    WORKFLOW_STARTED = "workflow_started"
    WORKFLOW_COMPLETED = "workflow_completed"
    WORKFLOW_FAILED = "workflow_failed"
    AGENT_STARTED = "agent_started"
    AGENT_COMPLETED = "agent_completed"
    AGENT_FAILED = "agent_failed"
    TOOL_STARTED = "tool_started"
    TOOL_COMPLETED = "tool_completed"
    TOOL_FAILED = "tool_failed"
    APPROVAL_REQUESTED = "approval_requested"
    APPROVAL_GRANTED = "approval_granted"
    APPROVAL_REJECTED = "approval_rejected"


DEFAULT_RETRY_LIMIT = 3
DEFAULT_TIMEOUT_SECONDS = 30
