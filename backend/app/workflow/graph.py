from langgraph.graph import END, StateGraph

from app.schemas.state import ProcurementWorkflowState


def initial_node(state: ProcurementWorkflowState):
    print("Initial node executed")
    return {"current_step": "initial"}


def final_node(state: ProcurementWorkflowState):
    print("Final node executed")
    return {"current_step": "completed", "approval_status": "approved"}


workflow = StateGraph(ProcurementWorkflowState)
workflow.add_node("initial_node", initial_node)
workflow.add_node("final_node", final_node)

workflow.set_entry_point("initial_node")
workflow.add_edge("initial_node", "final_node")
workflow.add_edge("final_node", END)

# In Phase 2 we will integrate a checkpointer
app_workflow = workflow.compile()
