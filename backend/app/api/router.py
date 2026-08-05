from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.auth import auth_router
from app.db.database import get_db
from app.schemas.api import EventResponse, WorkflowResponse, WorkflowStartRequest
from app.services.workflow_service import WorkflowService

api_router = APIRouter()
api_router.include_router(auth_router, tags=["auth"])


@api_router.post("/workflows/start", response_model=WorkflowResponse)
def start_workflow(req: WorkflowStartRequest, db: Session = Depends(get_db)):
    service = WorkflowService(db)
    wf = service.start_workflow(req)
    return WorkflowResponse(
        id=wf.id,
        status=wf.current_status,
        request=wf.original_request,
        created_at=wf.created_at,
        updated_at=wf.updated_at,
    )


@api_router.get("/workflows", response_model=list[WorkflowResponse])
def get_workflows(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    service = WorkflowService(db)
    wfs = service.get_workflows(skip=skip, limit=limit)
    return [
        WorkflowResponse(
            id=wf.id,
            status=wf.current_status,
            request=wf.original_request,
            created_at=wf.created_at,
            updated_at=wf.updated_at,
            current_agent=wf.state_json.get("current_agent") if wf.state_json else None,
        )
        for wf in wfs
    ]


@api_router.get("/workflows/{id}", response_model=WorkflowResponse)
def get_workflow(id: str, db: Session = Depends(get_db)):
    service = WorkflowService(db)
    wf = service.get_workflow(id)
    if not wf:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return WorkflowResponse(
        id=wf.id,
        status=wf.current_status,
        request=wf.original_request,
        created_at=wf.created_at,
        updated_at=wf.updated_at,
        current_agent=wf.state_json.get("current_agent") if wf.state_json else None,
    )


@api_router.get("/workflows/{id}/events", response_model=list[EventResponse])
def get_events(id: str, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    service = WorkflowService(db)
    events = service.get_events(id, skip=skip, limit=limit)
    return [
        EventResponse(
            id=ev.id,
            event_type=ev.event_type,
            payload=ev.payload,
            timestamp=ev.timestamp,
        )
        for ev in events
    ]


@api_router.get("/workflows/{id}/executions")
def get_executions(
    id: str, skip: int = 0, limit: int = 100, db: Session = Depends(get_db)
):
    service = WorkflowService(db)
    # Just returning raw dicts for brevity, normally you'd use a response model
    return service.get_executions(id, skip=skip, limit=limit)


@api_router.post("/workflows/{id}/cancel", response_model=WorkflowResponse)
def cancel_workflow(id: str, db: Session = Depends(get_db)):
    service = WorkflowService(db)
    wf = service.cancel_workflow(id)
    if not wf:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return WorkflowResponse(
        id=wf.id,
        status=wf.current_status,
        request=wf.original_request,
        created_at=wf.created_at,
        updated_at=wf.updated_at,
    )
