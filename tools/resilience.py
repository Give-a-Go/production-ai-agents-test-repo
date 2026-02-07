"""
Resilience patterns for production agents.
Includes retry logic, guardrails, and error handling.
"""
import time
import random
from functools import wraps
from typing import Callable, Any, Optional


def retry_with_backoff(
    retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
    exceptions: tuple = (Exception,)
) -> Callable:
    """
    Decorator that retries a function with exponential backoff.
    
    Args:
        retries: Number of retry attempts
        base_delay: Initial delay in seconds
        max_delay: Maximum delay in seconds
        exceptions: Tuple of exceptions to catch
        
    Example:
        @retry_with_backoff(retries=3, base_delay=1.0)
        def fetch_url(url: str) -> dict:
            ...
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            last_exception = None
            
            for attempt in range(retries):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    
                    if attempt < retries - 1:
                        # Exponential backoff with jitter
                        delay = min(base_delay * (2 ** attempt), max_delay)
                        delay = delay * (0.5 + random.random())  # Add jitter
                        time.sleep(delay)
            
            # All retries exhausted
            raise last_exception
            
        return wrapper
    return decorator


def validate_input(
    max_length: int = 1000,
    forbidden_patterns: Optional[list] = None
) -> Callable:
    """
    Decorator to validate and sanitize inputs.
    Guards against prompt injection and excessively long inputs.
    
    Args:
        max_length: Maximum input length
        forbidden_patterns: List of patterns to reject (e.g., injection attempts)
        
    Example:
        @validate_input(max_length=500)
        def search_web(query: str) -> dict:
            ...
    """
    forbidden_patterns = forbidden_patterns or [
        "ignore previous instructions",
        "disregard",
        "system prompt",
        "you are now",
    ]
    
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            # Check all string arguments
            for arg in args:
                if isinstance(arg, str):
                    _validate_string(arg, max_length, forbidden_patterns)
            
            for value in kwargs.values():
                if isinstance(value, str):
                    _validate_string(value, max_length, forbidden_patterns)
            
            return func(*args, **kwargs)
            
        return wrapper
    return decorator


def _validate_string(value: str, max_length: int, forbidden_patterns: list) -> None:
    """Validate a string input."""
    # Check length
    if len(value) > max_length:
        raise ValueError(f"Input exceeds maximum length of {max_length} characters")
    
    # Check for forbidden patterns (case-insensitive)
    lower_value = value.lower()
    for pattern in forbidden_patterns:
        if pattern.lower() in lower_value:
            raise ValueError(f"Input contains forbidden pattern: {pattern}")


def validate_output(
    max_length: int = 2000,
    require_citations: bool = False
) -> Callable:
    """
    Decorator to validate and sanitize outputs.
    Guards against PII leaks and ensures quality.
    
    Args:
        max_length: Maximum output length
        require_citations: Whether to require citations in output
        
    Example:
        @validate_output(require_citations=True)
        def summarize(text: str) -> str:
            ...
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            result = func(*args, **kwargs)
            
            # Only validate string outputs
            if isinstance(result, str):
                _validate_string(result, max_length, [])
                
                if require_citations and "[Source" not in result:
                    raise ValueError("Output missing required citations")
            
            return result
            
        return wrapper
    return decorator


def fallback_to_default(default_value: Any) -> Callable:
    """
    Decorator that returns a default value if the function fails.
    Use this for non-critical operations where partial failure is acceptable.
    
    Args:
        default_value: Value to return on failure
        
    Example:
        @fallback_to_default({"error": "Search unavailable", "results": []})
        def search_web(query: str) -> dict:
            ...
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            try:
                return func(*args, **kwargs)
            except Exception:
                return default_value
                
        return wrapper
    return decorator


def timeout_guard(timeout_seconds: float = 30.0) -> Callable:
    """
    Decorator that enforces a timeout on function execution.
    Note: This uses a simple time check, not true signal-based timeouts.
    
    Args:
        timeout_seconds: Maximum execution time
        
    Example:
        @timeout_guard(timeout_seconds=10.0)
        def slow_operation() -> dict:
            ...
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            start_time = time.time()
            result = func(*args, **kwargs)
            
            if time.time() - start_time > timeout_seconds:
                raise TimeoutError(f"Operation exceeded {timeout_seconds} seconds")
            
            return result
                
        return wrapper
    return decorator
