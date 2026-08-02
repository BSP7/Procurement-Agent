import json
import logging
from datetime import UTC, datetime
from contextvars import ContextVar
import uuid

# Context variables for request tracing
correlation_id_var: ContextVar[str] = ContextVar("correlation_id", default="")
workflow_id_var: ContextVar[str] = ContextVar("workflow_id", default="")
execution_id_var: ContextVar[str] = ContextVar("execution_id", default="")


class StructuredLogger(logging.Logger):
    def _log(
        self,
        level,
        msg,
        args,
        exc_info=None,
        extra=None,
        stack_info=False,
        stacklevel=1,
    ):
        if extra is None:
            extra = {}
            
        log_entry = {
            "timestamp": datetime.now(UTC).isoformat(),
            "level": logging.getLevelName(level),
            "correlation_id": correlation_id_var.get() or str(uuid.uuid4()),
            "workflow_id": workflow_id_var.get() or extra.get("workflow_id"),
            "execution_id": execution_id_var.get() or extra.get("execution_id"),
            "agent_name": extra.get("agent_name"),
            "tool_name": extra.get("tool_name"),
            "latency": extra.get("latency"),
            "status": extra.get("status"),
            "message": str(msg),
        }
        
        # Filter None
        log_entry = {k: v for k, v in log_entry.items() if v is not None}
        super()._log(
            level, json.dumps(log_entry), args, exc_info, extra, stack_info, stacklevel
        )


logging.setLoggerClass(StructuredLogger)
logger = logging.getLogger("agentic_procurement")
logger.setLevel(logging.INFO)
handler = logging.StreamHandler()
logger.addHandler(handler)
