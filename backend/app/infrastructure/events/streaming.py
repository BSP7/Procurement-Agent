import asyncio
import json
from collections.abc import AsyncGenerator

from fastapi import Request

from app.infrastructure.factory import InfrastructureFactory
from app.utils.logger import logger


class StreamingService:
    def __init__(self):
        self.bus = InfrastructureFactory.get_event_bus()

    async def stream_events(
        self, request: Request, workflow_id: str
    ) -> AsyncGenerator[str, None]:
        """Stream events to the client using Server-Sent Events (SSE)."""
        queue = asyncio.Queue()  # type: ignore

        def event_handler(payload: dict):
            # Check if this event belongs to the requested workflow
            if payload.get("workflow_id") == workflow_id:
                # We use threadsafe push because the event bus might trigger this from another thread (e.g. redis)
                try:
                    queue.put_nowait(payload)
                except asyncio.QueueFull:
                    logger.warning(
                        f"SSE Queue full for workflow {workflow_id}, dropping event."
                    )

        event_types = ["workflow_updated", "agent_executed", "tool_executed"]

        for et in event_types:
            self.bus.subscribe(et, event_handler)

        logger.info(f"Client connected to stream for workflow {workflow_id}")

        try:
            while True:
                if await request.is_disconnected():
                    logger.info(
                        f"Client disconnected from stream for workflow {workflow_id}"
                    )
                    break

                try:
                    # Wait for an event, or timeout to send a heartbeat
                    payload = await asyncio.wait_for(queue.get(), timeout=15.0)
                    data = json.dumps(payload)
                    yield f"data: {data}\n\n"
                except TimeoutError:
                    # Send a heartbeat comment to keep the connection alive
                    yield ": heartbeat\n\n"
                except Exception as e:
                    logger.error(f"Error in SSE stream for workflow {workflow_id}: {e}")
                    yield f"data: {json.dumps({'error': 'Internal Stream Error'})}\n\n"
                    break
        finally:
            logger.info(f"Cleaning up stream for workflow {workflow_id}")
