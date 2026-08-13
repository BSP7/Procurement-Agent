import threading
import uuid
from typing import Any

from sqlalchemy.orm import Session

from app.db.models import AgentExecution, EventLog, WorkflowExecution
from app.orchestrator.builder import create_workflow_graph
from app.repositories.workflow import agent_exec_repo, event_repo, wf_repo
from app.schemas.api import WorkflowStartRequest
from app.schemas.state import ProcurementWorkflowState
from app.utils.logger import logger


class WorkflowService:
    def __init__(self, db: Session, current_user=None):
        self.db = db
        self.current_user = current_user
        self.graph = create_workflow_graph()

    def start_workflow(self, req: WorkflowStartRequest) -> WorkflowExecution:
        workflow_id = str(uuid.uuid4())

        db_workflow = wf_repo.create(
            self.db,
            {
                "id": workflow_id,
                "current_status": "pending",
                "original_request": req.request,
                "state_json": {},
                "tenant_id": self.current_user.tenant_id if self.current_user else None,
                "requester_id": self.current_user.user_id if self.current_user else None,
            },
        )

        def run_graph(wid: str, request_text: str):
            from app.db.database import SessionLocal

            try:
                db_session = SessionLocal()
                initial_state = ProcurementWorkflowState(
                    workflow_id=wid,
                    request=request_text,
                    current_agent="Planner",
                    workflow_status="pending",
                    execution_plan=[],
                    events=[],
                    errors=[],
                    timestamps={},
                )

                final_state = None
                for output in self.graph.stream(initial_state, {"recursion_limit": 50}):
                    for node_name, state_update in output.items():
                        final_state = state_update
                        exec_log = {
                            "workflow_id": wid,
                            "agent_name": node_name,
                            "output_state": state_update,
                            "execution_time": 0.5,
                        }
                        agent_exec_repo.create(db_session, exec_log)

                wf = wf_repo.get(db_session, wid)
                if wf and final_state:
                    wf_repo.update(
                        db_session,
                        wf,
                        {
                            "current_status": final_state.get(
                                "workflow_status", "completed"
                            ),
                            "state_json": final_state,
                        },
                    )

            except Exception as e:
                logger.error(f"Workflow {wid} failed: {e}")
                # We can't use db_session here reliably if it failed to initialize,
                # but we will try to update the status using a new session if needed.
                try:
                    fallback_session = SessionLocal()
                    wf = wf_repo.get(fallback_session, wid)
                    if wf:
                        wf_repo.update(
                            fallback_session, wf, {"current_status": "failed"}
                        )
                    fallback_session.close()
                except Exception as inner_e:
                    logger.error(
                        f"Failed to update workflow {wid} status on error: {inner_e}"
                    )
            finally:
                if "db_session" in locals() and db_session:
                    db_session.close()

        threading.Thread(
            target=run_graph, args=(workflow_id, req.request), daemon=True
        ).start()

        return db_workflow

    def get_workflows(self, skip: int = 0, limit: int = 100) -> list[WorkflowExecution]:
        query = self.db.query(WorkflowExecution)
        if self.current_user:
            query = query.filter(WorkflowExecution.tenant_id == self.current_user.tenant_id)
        return query.offset(skip).limit(limit).all()

    def get_workflow(self, workflow_id: str) -> WorkflowExecution | None:  # type: ignore
        query = self.db.query(WorkflowExecution).filter(WorkflowExecution.id == workflow_id)
        if self.current_user:
            query = query.filter(WorkflowExecution.tenant_id == self.current_user.tenant_id)
        return query.first()

    def cancel_workflow(self, workflow_id: str) -> WorkflowExecution | None:
        wf = self.get_workflow(workflow_id)
        if wf and wf.current_status not in ["completed", "failed"]:
            wf_repo.update(self.db, wf, {"current_status": "cancelled"})  # type: ignore
        return wf

    def resume_workflow(
        self, workflow_id: str, payload: dict[str, Any]
    ) -> WorkflowExecution | None:
        wf = self.get_workflow(workflow_id)
        if not wf or wf.current_status != "paused":  # type: ignore
            return wf
        # type: ignore
        current_state: dict[str, Any] = wf.state_json or {}  # type: ignore
        current_state.update(payload)

        wf_repo.update(
            self.db, wf, {"current_status": "in_progress", "state_json": current_state}
        )

        def run_resumed_graph(wid: str, initial_state_dict: dict[str, Any]) -> None:
            from app.db.database import SessionLocal

            try:
                db_session = SessionLocal()
                # Parse back into the Pydantic model if necessary, or pass dict directly
                # LangGraph accepts dicts if State is TypedDict, but here we use a Pydantic BaseModel.
                initial_state = ProcurementWorkflowState(**initial_state_dict)  # type: ignore

                final_state = None
                for output in self.graph.stream(initial_state, {"recursion_limit": 50}):
                    for node_name, state_update in output.items():
                        final_state = state_update
                        exec_log = {
                            "workflow_id": wid,
                            "agent_name": node_name,
                            "output_state": state_update,
                            "execution_time": 0.5,
                        }
                        agent_exec_repo.create(db_session, exec_log)

                wf_db = wf_repo.get(db_session, wid)
                if wf_db and final_state:
                    # state_update might be dict or BaseModel
                    final_state_dict = (
                        final_state.model_dump()
                        if hasattr(final_state, "model_dump")
                        else (
                            final_state.dict()
                            if hasattr(final_state, "dict")
                            else final_state
                        )
                    )
                    wf_repo.update(
                        db_session,
                        wf_db,
                        {
                            "current_status": final_state_dict.get(
                                "workflow_status", "completed"
                            ),
                            "state_json": final_state_dict,
                        },
                    )

            except Exception as e:
                logger.error(f"Workflow {wid} failed during resume: {e}")
                try:
                    fallback_session = SessionLocal()
                    wf_fb = wf_repo.get(fallback_session, wid)
                    if wf_fb:
                        wf_repo.update(
                            fallback_session, wf_fb, {"current_status": "failed"}
                        )
                    fallback_session.close()
                except Exception as inner_e:
                    logger.error(
                        f"Failed to update workflow {wid} status on error: {inner_e}"
                    )
            finally:
                if "db_session" in locals() and db_session:
                    db_session.close()

        threading.Thread(
            target=run_resumed_graph, args=(workflow_id, current_state), daemon=True
        ).start()

        return wf

    def get_events(
        self, workflow_id: str, skip: int = 0, limit: int = 100
    ) -> list[EventLog]:
        wf = self.get_workflow(workflow_id)
        if not wf:
            return []
        return event_repo.get_by_workflow(self.db, workflow_id, skip, limit)

    def get_executions(
        self, workflow_id: str, skip: int = 0, limit: int = 100
    ) -> list[AgentExecution]:
        wf = self.get_workflow(workflow_id)
        if not wf:
            return []
        return agent_exec_repo.get_by_workflow(self.db, workflow_id, skip, limit)
