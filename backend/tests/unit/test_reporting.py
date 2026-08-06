from datetime import UTC, datetime
from unittest.mock import patch

from app.db.models import WorkflowExecution
from app.services.reporting.service import ReportService


@patch("app.services.reporting.service.event_repo.get_by_workflow")
@patch("app.services.reporting.service.agent_exec_repo.get_by_workflow")
def test_generate_markdown_report_empty(mock_agent_exec_repo, mock_event_repo):
    mock_agent_exec_repo.return_value = []
    mock_event_repo.return_value = []
    service = ReportService(db=None)
    workflow = WorkflowExecution(
        id="test-wf-123",
        current_status="completed",
        original_request="Test Request",
        state_json={},
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )

    report = service.generate_markdown_report("test-wf-123", workflow)

    assert "# Procurement Execution Report: test-wf-123" in report
    assert "Test Request" in report
    assert "No planner output available." in report
    assert "No vendor evaluation available." in report


@patch("app.services.reporting.service.event_repo.get_by_workflow")
@patch("app.services.reporting.service.agent_exec_repo.get_by_workflow")
def test_generate_markdown_report_populated(mock_agent_exec_repo, mock_event_repo):
    mock_agent_exec_repo.return_value = []
    mock_event_repo.return_value = []
    service = ReportService(db=None)
    workflow = WorkflowExecution(
        id="test-wf-456",
        current_status="completed",
        original_request="Buy laptops",
        state_json={
            "planner_output": {
                "execution_plan": ["Requirement", "Vendor"],
                "reasoning": "Standard plan",
                "confidence_score": 0.95,
            },
            "requirement": {
                "category": "IT",
                "quantity": 10,
                "is_complete": True,
                "specifications": {"RAM": "16GB"},
            },
            "vendor_shortlist": [
                {"name": "Dell", "id": "1", "score": 9.0, "reasoning": "Good"}
            ],
            "negotiation_result": {
                "selected_vendor_id": "1",
                "agreed_price": 1000,
                "target_price": 1200,
                "savings_achieved": 200,
                "negotiation_notes": "Bulk discount",
            },
            "purchase_order": {
                "po_number": "PO-123",
                "amount": 10000,
                "details": "10 laptops",
            },
        },
        created_at=datetime.now(UTC),
        updated_at=datetime.now(UTC),
    )

    report = service.generate_markdown_report("test-wf-456", workflow)

    assert "## Planner Agent Output" in report
    assert "Standard plan" in report
    assert "## Requirement Analysis" in report
    assert "16GB" in report
    assert "## Vendor Evaluation" in report
    assert "Dell" in report
    assert "## Negotiation Summary" in report
    assert "Bulk discount" in report
    assert "## Purchase Order" in report
    assert "PO-123" in report
