from app.agents.negotiation import NegotiationAgent
from app.agents.planner import PlannerAgent
from app.agents.purchase_order import PurchaseOrderAgent
from app.agents.requirement import RequirementAgent
from app.agents.supervisor import SupervisorAgent
from app.agents.vendor import VendorAgent
from app.llm.gateway import LLMGateway
from app.schemas.state import ProcurementWorkflowState


def test_planner_agent(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "mock-key")

    def mock_invoke(*args, **kwargs):
        return {
            "content": '{"execution_plan": ["Requirement", "Vendor"], "workflow_template": "IT Procurement", "routing_flags": {}, "reasoning": "Standard IT buy", "confidence": 0.9}',
            "prompt_tokens": 10,
            "completion_tokens": 10,
            "total_tokens": 20,
            "model": "gpt-4o",
            "latency": 0.1,
        }

    monkeypatch.setattr(LLMGateway, "invoke", mock_invoke)

    agent = PlannerAgent(llm_gateway=LLMGateway())
    state = ProcurementWorkflowState(request="Buy 5 laptops", execution_history=[])
    new_state = agent.execute(state)
    assert new_state["execution_plan"] == ["Requirement", "Vendor"]


def test_requirement_agent(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "mock-key")

    def mock_invoke(*args, **kwargs):
        return {
            "content": '{"items": [{"name": "laptop", "quantity": 5, "specifications": {"ram": "16GB"}}], "category": "IT Equipment", "budget": 5000.0, "currency": "USD", "missing_fields": [], "confidence": 0.9, "reasoning": "Standard request"}',
            "prompt_tokens": 10,
            "completion_tokens": 10,
            "total_tokens": 20,
            "model": "gpt-4o",
            "latency": 0.1,
        }

    monkeypatch.setattr(LLMGateway, "invoke", mock_invoke)

    agent = RequirementAgent(llm_gateway=LLMGateway())
    state = ProcurementWorkflowState(request="Buy 5 laptops")
    new_state = agent.execute(state)
    assert new_state["requirement"]["category"] == "IT Equipment"
    assert new_state["requirement"]["items"][0]["quantity"] == 5


def test_vendor_agent(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "mock-key")

    def mock_invoke(*args, **kwargs):
        return {
            "content": '{"ranked_vendors": [{"id": 1, "name": "Dell", "url": "https://dell.com", "score": 9.5, "reasoning": "Top tier"}], "reasoning": "Good match", "confidence": 0.9}',
            "prompt_tokens": 10,
            "completion_tokens": 10,
            "total_tokens": 20,
            "model": "gpt-4o",
            "latency": 0.1,
        }

    monkeypatch.setattr(LLMGateway, "invoke", mock_invoke)

    agent = VendorAgent(llm_gateway=LLMGateway())
    state = ProcurementWorkflowState(
        request="Buy 5 laptops",
        requirement={
            "category": "IT Equipment",
            "specifications": {"ram": "16GB"},
            "quantity": 5,
            "is_complete": True,
            "missing_fields": [],
        },
    )
    new_state = agent.execute(state)
    assert len(new_state["vendor_shortlist"]) == 1
    assert new_state["vendor_shortlist"][0]["name"] == "Dell"


def test_negotiation_agent(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "mock-key")

    def mock_invoke(*args, **kwargs):
        return {
            "content": '{"selected_vendor_id": "1", "strategy": "Aggressive discount", "opening_offer": 4000.0, "target_price": 4500.0, "agreed_price": 4500.0, "savings_achieved": 500.0, "negotiation_notes": "Bulk discount applied", "confidence": 0.9}',
            "prompt_tokens": 10,
            "completion_tokens": 10,
            "total_tokens": 20,
            "model": "gpt-4o",
            "latency": 0.1,
        }

    monkeypatch.setattr(LLMGateway, "invoke", mock_invoke)

    agent = NegotiationAgent(llm_gateway=LLMGateway())
    state = ProcurementWorkflowState(
        request="Buy 5 laptops",
        vendor_shortlist=[
            {"vendor_id": 1, "name": "Dell", "score": 9.5, "reasoning": "Good match"}
        ],
    )
    new_state = agent.execute(state)
    assert new_state["negotiation_result"]["target_price"] == 4500.0
    assert new_state["negotiation_result"]["savings_achieved"] == 500.0


def test_purchase_order_agent(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "mock-key")

    def mock_invoke(*args, **kwargs):
        return {
            "content": "These are the notes from the LLM.",
            "prompt_tokens": 10,
            "completion_tokens": 10,
            "total_tokens": 20,
            "model": "gpt-4o",
            "latency": 0.1,
        }

    monkeypatch.setattr(LLMGateway, "invoke", mock_invoke)

    agent = PurchaseOrderAgent(llm_gateway=LLMGateway())
    state = ProcurementWorkflowState(
        request="Buy 5 laptops",
        negotiation_result={
            "selected_vendor_id": 1,
            "target_price": 4500,
            "agreed_price": 4500,
            "savings_achieved": 500,
            "negotiation_notes": "Bulk discount applied",
        },
    )
    new_state = agent.execute(state)
    assert new_state["purchase_order"]["po_number"].startswith("PO-")
    assert new_state["purchase_order"]["amount"] == 4500


def test_supervisor_agent():
    agent = SupervisorAgent()

    # Test normal progression
    state = ProcurementWorkflowState(
        execution_plan=["Requirement", "Vendor"],
        current_agent="Planner",
        workflow_status="in_progress",
    )
    new_state = agent.execute(state)
    assert new_state["current_agent"] == "Requirement"

    # Test completion
    state2 = ProcurementWorkflowState(
        execution_plan=["Requirement", "Vendor"],
        current_agent="Vendor",
        workflow_status="in_progress",
    )
    new_state2 = agent.execute(state2)
    assert new_state2["workflow_status"] == "completed"
