from typing import Any, Dict, Optional
from pydantic import BaseModel
from enum import Enum

class RetryClassification(str, Enum):
    TRANSIENT = "TRANSIENT"
    PERMANENT = "PERMANENT"

class RetryPolicy(BaseModel):
    max_retries: int = 3
    base_delay_seconds: int = 2
    max_delay_seconds: int = 30
    exponential_backoff: bool = True

class RetryContext(BaseModel):
    attempt: int = 0
    classification: RetryClassification = RetryClassification.TRANSIENT
    last_error: Optional[str] = None
    context_data: Dict[str, Any] = {}
