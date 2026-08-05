from sqlalchemy.orm import Session

from app.db.models import AgentExecution, EventLog, PurchaseOrder, WorkflowExecution
from app.repositories.base import BaseRepository


class WorkflowExecutionRepository(BaseRepository[WorkflowExecution]):
    def __init__(self):
        super().__init__(WorkflowExecution)

    def get_all(
        self, db: Session, skip: int = 0, limit: int = 100
    ) -> list[WorkflowExecution]:
        return db.query(WorkflowExecution).offset(skip).limit(limit).all()


class AgentExecutionRepository(BaseRepository[AgentExecution]):
    def __init__(self):
        super().__init__(AgentExecution)

    def get_by_workflow(
        self, db: Session, workflow_id: str, skip: int = 0, limit: int = 100
    ) -> list[AgentExecution]:
        return (
            db.query(AgentExecution)
            .filter(AgentExecution.workflow_id == workflow_id)
            .offset(skip)
            .limit(limit)
            .all()
        )


class EventLogRepository(BaseRepository[EventLog]):
    def __init__(self):
        super().__init__(EventLog)

    def get_by_workflow(
        self, db: Session, workflow_id: str, skip: int = 0, limit: int = 100
    ) -> list[EventLog]:
        return (
            db.query(EventLog)
            .filter(EventLog.workflow_id == workflow_id)
            .offset(skip)
            .limit(limit)
            .all()
        )


class PurchaseOrderRepository(BaseRepository[PurchaseOrder]):
    def __init__(self):
        super().__init__(PurchaseOrder)


wf_repo = WorkflowExecutionRepository()
agent_exec_repo = AgentExecutionRepository()
event_repo = EventLogRepository()
po_repo = PurchaseOrderRepository()
