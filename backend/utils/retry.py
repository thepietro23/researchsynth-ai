"""
Retry utility for agent LLM calls.
Wraps any callable with exponential backoff — handles Groq rate limits and transient errors.

Usage:
    from utils.retry import with_retry

    @with_retry(max_attempts=3, base_delay=2.0)
    def my_agent_call(state):
        ...
"""

import time
import functools
import logging
from typing import Callable, Type

logger = logging.getLogger(__name__)


def with_retry(
    max_attempts: int = 3,
    base_delay: float = 2.0,
    backoff_factor: float = 2.0,
    retriable_exceptions: tuple[Type[Exception], ...] = (Exception,),
):
    """
    Decorator: retry a function with exponential backoff.

    Args:
        max_attempts:         Total attempts (including first try)
        base_delay:           Seconds to wait after first failure
        backoff_factor:       Multiply delay by this after each failure
        retriable_exceptions: Only retry on these exception types
    """
    def decorator(fn: Callable) -> Callable:
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            delay = base_delay
            last_exc = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return fn(*args, **kwargs)
                except retriable_exceptions as e:
                    last_exc = e
                    if attempt == max_attempts:
                        logger.error(f"[retry] {fn.__name__} failed after {max_attempts} attempts: {e}")
                        raise
                    logger.warning(
                        f"[retry] {fn.__name__} attempt {attempt}/{max_attempts} failed: {e}. "
                        f"Retrying in {delay:.1f}s..."
                    )
                    time.sleep(delay)
                    delay *= backoff_factor
            raise last_exc  # unreachable but satisfies type checkers
        return wrapper
    return decorator
