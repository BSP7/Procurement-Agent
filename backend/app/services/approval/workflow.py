from app.services.approval.models import ApprovalChain, ApprovalDecision, ApprovalStage
from app.services.governance.models import GovernanceDecision


class ApprovalWorkflow:
    def __init__(self):
        self._chains = {}

    def build_chain(
        self, workflow_id: str, governance_decision: GovernanceDecision
    ) -> ApprovalChain:
        stages = []
        # In a real app this would map roles to specific users/groups dynamically
        if governance_decision.required_approvers:
            stage = ApprovalStage(
                stage_name="Governance Review",
                approvers=governance_decision.required_approvers,
                is_parallel=True,
            )
            stages.append(stage)

        chain = ApprovalChain(workflow_id=workflow_id, stages=stages)
        self._chains[workflow_id] = chain
        return chain

    def record_decision(
        self, workflow_id: str, approver: str, decision: str, notes: str | None = None
    ) -> ApprovalChain:
        chain = self._chains.get(workflow_id)
        if not chain:
            raise ValueError(f"No active approval chain for workflow {workflow_id}")

        current_stage = chain.stages[chain.current_stage_index]
        if approver not in current_stage.approvers:
            raise ValueError(f"User {approver} is not authorized for current stage.")

        decision_record = ApprovalDecision(
            approver=approver, status=decision, notes=notes
        )
        current_stage.decisions.append(decision_record)

        # Basic evaluate logic
        if decision == "REJECTED":
            current_stage.status = "REJECTED"
            chain.status = "REJECTED"
        elif decision == "APPROVED":
            # Check if all required approved (assuming parallel requires all for this prototype)
            if len(
                [d for d in current_stage.decisions if d.status == "APPROVED"]
            ) >= len(current_stage.approvers):
                current_stage.status = "APPROVED"
                if chain.current_stage_index + 1 < len(chain.stages):
                    chain.current_stage_index += 1
                else:
                    chain.status = "APPROVED"

        return chain
