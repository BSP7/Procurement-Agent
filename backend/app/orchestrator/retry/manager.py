import abc
import time
from collections.abc import Callable
from typing import Any

from app.orchestrator.retry.models import RetryClassification, RetryContext, RetryPolicy
from app.utils.logger import logger


class IRetryManager(abc.ABC):
    @abc.abstractmethod
    def execute_with_retry(self, func: Callable, *args, **kwargs) -> Any:
        pass


class RetryManager(IRetryManager):
    def __init__(self, policy: RetryPolicy):
        self.policy = policy

    def _calculate_delay(self, attempt: int) -> float:
        if not self.policy.exponential_backoff:
            return self.policy.base_delay_seconds

        delay = self.policy.base_delay_seconds * (2**attempt)
        return min(delay, self.policy.max_delay_seconds)

    def execute_with_retry(self, func: Callable, *args, **kwargs) -> Any:
        context = RetryContext()

        while context.attempt < self.policy.max_retries:
            try:
                return func(*args, **kwargs)
            except Exception as e:
                context.attempt += 1
                context.last_error = str(e)

                # In a real system, classify exception here. Assume transient for now unless explicitly PermanentError
                if "PermanentError" in str(type(e)):
                    context.classification = RetryClassification.PERMANENT
                    logger.error(f"Permanent failure executing {func.__name__}: {e}")
                    raise

                if context.attempt >= self.policy.max_retries:
                    logger.error(
                        f"Max retries ({self.policy.max_retries}) exhausted for {func.__name__}: {e}"
                    )
                    raise

                delay = self._calculate_delay(context.attempt)
                logger.warning(
                    f"Execution failed for {func.__name__}. Retrying in {delay}s (Attempt {context.attempt}/{self.policy.max_retries}). Error: {e}"
                )
                time.sleep(delay)
