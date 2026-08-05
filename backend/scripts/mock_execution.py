# Mocking the OPENAI_API_KEY for local mock testing
import os
import uuid

from app.llm.gateway import LLMGateway
from app.orchestrator.builder import create_workflow_graph
from app.schemas.state import ProcurementWorkflowState

os.environ["OPENAI_API_KEY"] = "mock-key"


def mock_invoke(*args, **kwargs):
    # Mock LLM invoke so it doesn't try to call real OpenAI
    # For testing we just return dummy standard output
    return {
        "content": '```json\n{"execution_plan": ["Requirement", "Vendor", "Negotiation", "PurchaseOrder"], "workflow_template": "standard", "routing_flags": {}}\n```',
        "prompt_tokens": 10,
        "completion_tokens": 10,
        "total_tokens": 20,
        "model": "gpt-4o-mini",
        "latency": 0.5,
    }


LLMGateway.invoke = mock_invoke  # type: ignore


def main():
    graph = create_workflow_graph()

    initial_state = ProcurementWorkflowState(
        workflow_id=str(uuid.uuid4()),
        request="We need 10 new Dell XPS laptops for the engineering team ASAP.",
        current_agent="Planner",
        workflow_status="pending",
        execution_plan=[],
        events=[],
        errors=[],
        timestamps={},
    )

    print(f"Starting workflow {initial_state['workflow_id']}...")

    try:
        # Run the graph
        for output in graph.stream(initial_state, {"recursion_limit": 50}):
            for node_name, state_update in output.items():
                print(f"--- Completed Node: {node_name} ---")
                if "current_agent" in state_update:
                    print(f"Next Agent: {state_update['current_agent']}")
    except Exception as e:
        print(f"Workflow failed: {e}")

    print("Workflow complete.")


if __name__ == "__main__":
    main()
