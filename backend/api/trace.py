from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.services.workflow_service import WorkflowService

router = APIRouter(prefix="/workflows", tags=["Trace Viewer"])


@router.get("/{workflow_id}/trace")
async def get_workflow_trace(
    workflow_id: str, db: Session = Depends(get_db)
) -> dict[str, Any]:
    service = WorkflowService(db)
    executions = service.get_executions(workflow_id)

    trace_data = []
    for exec_item in executions:
        trace_data.append(
            {
                "id": exec_item.id,
                "agent_name": exec_item.agent_name,
                "execution_time": exec_item.execution_time,
                "created_at": (
                    exec_item.created_at.isoformat() if exec_item.created_at else None
                ),
                "input_state": exec_item.input_state,
                "output_state": exec_item.output_state,
            }
        )

    return {"workflow_id": workflow_id, "trace": trace_data}


@router.get("/{workflow_id}/explanations")
async def get_workflow_explanations(workflow_id: str) -> dict[str, Any]:
    # Placeholder for ExplainabilityService.get_explanations
    return {"workflow_id": workflow_id, "explanations": []}


@router.get("/{workflow_id}/snapshots")
async def get_workflow_snapshots(workflow_id: str) -> dict[str, Any]:
    # Placeholder for fetching checkpoints
    return {"workflow_id": workflow_id, "snapshots": []}


@router.post("/{workflow_id}/resume")
async def resume_workflow(
    workflow_id: str, payload: dict[str, Any], db: Session = Depends(get_db)
) -> dict[str, Any]:
    service = WorkflowService(db)
    wf = service.resume_workflow(workflow_id, payload)
    if not wf or wf.current_status != "in_progress":
        raise HTTPException(
            status_code=400,
            detail="Workflow could not be resumed (maybe it is not paused?)",
        )
    return {"status": "resumed", "workflow_id": wf.id}


@router.post("/{workflow_id}/retry")
async def retry_workflow(workflow_id: str) -> dict[str, str]:
    # Retry from last failed point
    return {"status": "retrying"}


@router.post("/{workflow_id}/reflect")
async def trigger_reflection(workflow_id: str) -> dict[str, str]:
    # Manually trigger reflection
    return {"status": "reflection_triggered"}
