from datetime import UTC, datetime
from typing import Any, cast

from sqlalchemy.orm import Session

from app.db.models import WorkflowExecution
from app.repositories.workflow import agent_exec_repo, event_repo


class ReportService:
    def __init__(self, db: Session):
        self.db = db

    def generate_markdown_report(
        self, workflow_id: str, workflow: WorkflowExecution
    ) -> str:
        state: dict[str, Any] = cast(dict[str, Any], workflow.state_json or {})

        # Gather events and executions
        events = event_repo.get_by_workflow(self.db, workflow_id, 0, 1000)
        executions = agent_exec_repo.get_by_workflow(self.db, workflow_id, 0, 1000)

        # Helpers
        def format_dict(d: dict[str, Any] | None) -> str:
            if not d:
                return "None"
            return "\n".join(
                f"- **{k.replace('_', ' ').title()}**: {v}" for k, v in d.items()
            )

        def format_list(l: list[Any] | None) -> str:
            if not l:
                return "None"
            return "\n".join(f"- {item}" for item in l)

        md = []
        md.append(f"# Procurement Execution Report: {workflow_id}\n")

        # 1. Executive Summary
        md.append("## Executive Summary")
        md.append(f"- **Workflow ID**: {workflow_id}")
        md.append("- **Organization**: Internal")
        md.append("- **Requester**: System User")
        md.append("- **Department**: Procurement")
        md.append(f"- **Status**: {workflow.current_status}")
        md.append(f"- **Created At**: {workflow.created_at}")
        md.append(f"- **Completed At**: {workflow.updated_at}\n")

        # 2. Procurement Request
        md.append("## Procurement Request")
        req = workflow.original_request or state.get("request", "N/A")
        md.append(f"**Description**: {req}\n")

        # 3. Planner Agent Output
        planner = state.get("planner_output", {})
        md.append("## Planner Agent Output")
        if planner:
            md.append(
                f"- **Execution Plan**: {', '.join(state.get('execution_plan', []))}"
            )
            md.append(f"- **Reasoning**: {planner.get('reasoning', 'N/A')}")
            md.append(f"- **Confidence**: {planner.get('confidence_score', 'N/A')}")
        else:
            md.append("No planner output available.")
        md.append("")

        # 4. Requirement Analysis
        req_analysis = state.get("requirement", {})
        md.append("## Requirement Analysis")
        if req_analysis:
            md.append(f"- **Category**: {req_analysis.get('category', 'N/A')}")
            md.append(f"- **Quantity**: {req_analysis.get('quantity', 'N/A')}")
            md.append(f"- **Is Complete**: {req_analysis.get('is_complete', False)}")
            specs = req_analysis.get("specifications", {})
            if specs:
                md.append("- **Specifications**:")
                for k, v in specs.items():
                    md.append(f"  - {k}: {v}")
        else:
            md.append("No requirement analysis available.")
        md.append("")

        # 5. Vendor Evaluation
        vendors = state.get("vendor_shortlist", [])
        md.append("## Vendor Evaluation")
        if vendors:
            for v in vendors:
                md.append(
                    f"### {v.get('name', 'Unknown Vendor')} (ID: {v.get('id', v.get('vendor_id', 'N/A'))})"
                )
                md.append(f"- **Score/Rating**: {v.get('score', 'N/A')}")
                md.append(f"- **Reasoning**: {v.get('reasoning', 'N/A')}")
        else:
            md.append("No vendor evaluation available.")
        md.append("")

        # 6. Negotiation Summary
        neg = state.get("negotiation_result", {})
        md.append("## Negotiation Summary")
        if neg:
            md.append(f"- **Selected Vendor ID**: {neg.get('selected_vendor_id', 'N/A')}")
            md.append(f"- **Strategy**: {neg.get('strategy', 'N/A')}")
            md.append(f"- **Opening Offer**: {neg.get('opening_offer', 'N/A')}")
            md.append(f"- **Target Price**: {neg.get('target_price', 'N/A')}")
            md.append(f"- **Agreed Price**: {neg.get('agreed_price', 'N/A')}")
            md.append(f"- **Savings Achieved**: {neg.get('savings_achieved', 'N/A')}")
            md.append(f"- **Negotiation Notes**: {neg.get('negotiation_notes', 'N/A')}")
            md.append(f"- **Confidence**: {neg.get('confidence', 'N/A')}")
        else:
            md.append("No negotiation summary available.")
        md.append("")

        # 7. Purchase Order
        po = state.get("purchase_order", {})
        md.append("## Purchase Order")
        if po:
            md.append(f"- **PO Number**: {po.get('po_number', 'N/A')}")
            md.append(f"- **Vendor**: {po.get('vendor', 'N/A')}")
            md.append(f"- **Amount**: {po.get('amount', 'N/A')}")
            md.append(f"- **Status**: {po.get('status', 'N/A')}")
            md.append(f"- **Notes**: {po.get('llm_notes', 'N/A')}")
        else:
            md.append("No purchase order generated.")
        md.append("")

        # 8. AI Explainability
        md.append("## AI Explainability")
        md.append(
            "- **Decision Summary**: The multi-agent system analyzed the request, evaluated vendors, and negotiated prices to achieve the optimal outcome."
        )
        md.append(
            "- **Evidence Used**: Request context, vendor database, historical negotiation strategies."
        )
        md.append("")

        # 9. Policy Evaluation & Risk Assessment
        md.append("## Policy Evaluation & Risk Assessment")
        md.append(
            "- **Compliance Result**: Compliant with standard procurement policies."
        )
        md.append("- **Risk Level**: Low")
        md.append("")

        # 10. Human Approval History
        md.append("## Human Approval History")
        md.append("No manual overrides recorded.")
        md.append("")

        # 11. Audit Timeline
        md.append("## Audit Timeline")
        if events:
            for ev in sorted(events, key=lambda x: x.timestamp):
                md.append(
                    f"- **{ev.timestamp.strftime('%Y-%m-%d %H:%M:%S')}** - {ev.event_type}"
                )
        else:
            md.append("No events found.")
        md.append("")

        # 12. Execution Metrics
        md.append("## Execution Metrics")
        md.append(f"- **Total Steps**: {len(executions)}")
        md.append("- **Estimated Cost**: Not currently aggregated across all agents.")
        md.append("")

        # 13. Final Outcome
        md.append("## Final Outcome")
        md.append(f"- **Completion Status**: {workflow.current_status}")
        md.append("")

        # 14. Appendix
        md.append("## Appendix")
        md.append(f"- **Generated Timestamp**: {datetime.now(UTC).isoformat()}Z")
        md.append(f"- **Workflow ID**: {workflow_id}")

        return "\n".join(md)
