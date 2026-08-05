from typing import Any

from app.services.workflow_snapshots.models import WorkflowSnapshot
from app.utils.logger import logger


class WorkflowSnapshotService:
    def __init__(self, db_session):
        self.db = db_session
        self._snapshots: dict[str, list[WorkflowSnapshot]] = {}

    def save_checkpoint(
        self, workflow_id: str, checkpoint_name: str, state_payload: dict[str, Any]
    ):
        snapshot = WorkflowSnapshot(
            workflow_id=workflow_id,
            checkpoint_name=checkpoint_name,
            state_payload=state_payload,
            version=len(self._snapshots.get(workflow_id, [])) + 1,
        )

        if workflow_id not in self._snapshots:
            self._snapshots[workflow_id] = []

        self._snapshots[workflow_id].append(snapshot)
        logger.info(
            f"Saved snapshot checkpoint '{checkpoint_name}' for workflow {workflow_id}"
        )

    def load_latest_snapshot(self, workflow_id: str) -> WorkflowSnapshot | None:
        snapshots = self._snapshots.get(workflow_id, [])
        if not snapshots:
            return None
        return snapshots[-1]

    def load_snapshot_by_checkpoint(
        self, workflow_id: str, checkpoint_name: str
    ) -> WorkflowSnapshot | None:
        snapshots = self._snapshots.get(workflow_id, [])
        for s in reversed(snapshots):
            if s.checkpoint_name == checkpoint_name:
                return s
        return None
