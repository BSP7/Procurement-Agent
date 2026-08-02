from langgraph.graph import END, StateGraph

from app.agents.registry import agent_registry
from app.schemas.state import ProcurementWorkflowState


def route_next_node(state: ProcurementWorkflowState) -> str:
    status = state.get("workflow_status")
    next_agent = state.get("current_agent")

    if status == "completed" or not next_agent or next_agent == "end":
        return END

    return next_agent


def create_workflow_graph():
    workflow = StateGraph(ProcurementWorkflowState)

    # Define Nodes
    workflow.add_node(
        "Planner", lambda state: agent_registry.get_agent("Planner").execute(state)
    )
    workflow.add_node(
        "Supervisor",
        lambda state: agent_registry.get_agent("Supervisor").execute(state),
    )
    workflow.add_node(
        "Requirement",
        lambda state: agent_registry.get_agent("Requirement").execute(state),
    )
    workflow.add_node(
        "Vendor", lambda state: agent_registry.get_agent("Vendor").execute(state)
    )
    workflow.add_node(
        "Negotiation",
        lambda state: agent_registry.get_agent("Negotiation").execute(state),
    )
    workflow.add_node(
        "PurchaseOrder",
        lambda state: agent_registry.get_agent("PurchaseOrder").execute(state),
    )

    # Define Edges
    workflow.set_entry_point("Planner")

    # After planner, always go to supervisor
    workflow.add_edge("Planner", "Supervisor")

    # After any specific agent, return to supervisor for routing
    workflow.add_edge("Requirement", "Supervisor")
    workflow.add_edge("Vendor", "Supervisor")
    workflow.add_edge("Negotiation", "Supervisor")
    workflow.add_edge("PurchaseOrder", "Supervisor")

    # Supervisor routes dynamically
    workflow.add_conditional_edges("Supervisor", route_next_node)

    return workflow.compile()
