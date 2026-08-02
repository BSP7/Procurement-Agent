from fastapi import APIRouter, Request, Depends
from fastapi.responses import StreamingResponse
from app.infrastructure.events.streaming import StreamingService
from app.infrastructure.auth.rbac import standard_access

stream_router = APIRouter()
streaming_service = StreamingService()

@stream_router.get("/workflows/{workflow_id}/stream")
async def stream_workflow_events(
    workflow_id: str,
    request: Request,
    # Temporarily bypass auth in development unless a token is passed, or require standard access
    # user=Depends(standard_access) 
):
    """
    Server-Sent Events endpoint for a specific workflow.
    Provides real-time updates for workflow states, agent executions, and tool calls.
    """
    return StreamingResponse(
        streaming_service.stream_events(request, workflow_id),
        media_type="text/event-stream"
    )
