from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.auth import auth_router
from app.api.erp_sandbox import erp_sandbox_router
from app.db.database import get_db
from app.infrastructure.auth.rbac import standard_access
from app.schemas.api import EventResponse, WorkflowResponse, WorkflowStartRequest
from app.services.reporting.service import ReportService
from app.services.workflow_service import WorkflowService

api_router = APIRouter()
api_router.include_router(auth_router, tags=["auth"])
api_router.include_router(erp_sandbox_router, prefix="/sandbox/erp", tags=["sandbox-erp"])


@api_router.post("/workflows/start", response_model=WorkflowResponse)
def start_workflow(req: WorkflowStartRequest, db: Session = Depends(get_db), current_user = Depends(standard_access)):
    service = WorkflowService(db, current_user)
    wf = service.start_workflow(req)
    return WorkflowResponse(
        id=wf.id,  # type: ignore
        status=wf.current_status,  # type: ignore
        request=wf.original_request,  # type: ignore
        created_at=wf.created_at,  # type: ignore
        updated_at=wf.updated_at,  # type: ignore
    )


@api_router.get("/workflows", response_model=list[WorkflowResponse])
def get_workflows(skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user = Depends(standard_access)):
    service = WorkflowService(db, current_user)
    wfs = service.get_workflows(skip=skip, limit=limit)
    return [
        WorkflowResponse(
            id=wf.id,  # type: ignore
            status=wf.current_status,  # type: ignore
            request=wf.original_request,  # type: ignore
            created_at=wf.created_at,  # type: ignore
            updated_at=wf.updated_at,  # type: ignore
            current_agent=wf.state_json.get("current_agent") if wf.state_json else None,
        )
        for wf in wfs
    ]


@api_router.get("/workflows/{id}", response_model=WorkflowResponse)
def get_workflow(id: str, db: Session = Depends(get_db), current_user = Depends(standard_access)):
    service = WorkflowService(db, current_user)
    wf = service.get_workflow(id)
    if not wf:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return WorkflowResponse(
        id=wf.id,  # type: ignore
        status=wf.current_status,  # type: ignore
        request=wf.original_request,  # type: ignore
        created_at=wf.created_at,  # type: ignore
        updated_at=wf.updated_at,  # type: ignore
        current_agent=wf.state_json.get("current_agent") if wf.state_json else None,
    )


@api_router.get("/workflows/{id}/events", response_model=list[EventResponse])
def get_events(id: str, skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user = Depends(standard_access)):
    service = WorkflowService(db, current_user)
    events = service.get_events(id, skip=skip, limit=limit)
    return [
        EventResponse(
            id=ev.id,  # type: ignore
            event_type=ev.event_type,  # type: ignore
            payload=ev.payload,  # type: ignore
            timestamp=ev.timestamp,  # type: ignore
        )
        for ev in events
    ]


@api_router.get("/workflows/{id}/executions")
def get_executions(
    id: str, skip: int = 0, limit: int = 100, db: Session = Depends(get_db), current_user = Depends(standard_access)
):
    service = WorkflowService(db, current_user)
    # Just returning raw dicts for brevity, normally you'd use a response model
    return service.get_executions(id, skip=skip, limit=limit)


@api_router.get("/workflows/{id}/report")
def get_workflow_report(id: str, format: str = "md", db: Session = Depends(get_db), current_user = Depends(standard_access)):
    wf_service = WorkflowService(db, current_user)
    wf = wf_service.get_workflow(id)
    if not wf:
        raise HTTPException(status_code=404, detail="Workflow not found")

    report_service = ReportService(db)
    if format == "md":
        report = report_service.generate_markdown_report(id, wf)
        return {"report_markdown": report}
    else:
        raise HTTPException(status_code=400, detail="Format not supported")


@api_router.post("/workflows/{id}/cancel", response_model=WorkflowResponse)
def cancel_workflow(id: str, db: Session = Depends(get_db), current_user = Depends(standard_access)):
    service = WorkflowService(db, current_user)
    wf = service.cancel_workflow(id)
    if not wf:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return WorkflowResponse(
        id=wf.id,  # type: ignore
        status=wf.current_status,  # type: ignore
        request=wf.original_request,  # type: ignore
        created_at=wf.created_at,  # type: ignore
        updated_at=wf.updated_at,  # type: ignore
    )
