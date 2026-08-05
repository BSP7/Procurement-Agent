from enum import Enum
from typing import Any

from pydantic import BaseModel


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
    last_error: str | None = None
    context_data: dict[str, Any] = {}
