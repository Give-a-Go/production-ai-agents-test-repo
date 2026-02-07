"""
Logging utilities for production observability.
Supports PostHog for both structured logging and product analytics.
"""
import logging
import time
import os
from typing import Any, Dict, Optional
from functools import wraps

# Optional imports - won't break if not installed
try:
    from posthog import Posthog
    HAS_POSTHOG = True
except ImportError:
    HAS_POSTHOG = False


class PostHogLoggingHandler(logging.Handler):
    """
    Custom logging handler that sends structured logs to PostHog as events.
    Falls back gracefully if PostHog is unavailable.
    """
    
    def __init__(self, posthog_logger: 'PostHogLogger'):
        super().__init__()
        self.posthog_logger = posthog_logger
        
    def emit(self, record: logging.LogRecord) -> None:
        """Send log entry to PostHog as a structured event."""
        if not self.posthog_logger.enabled:
            return
            
        # Capture the log as a PostHog event
        self.posthog_logger.capture_log_event(
            session_id=getattr(record, "session_id", "unknown"),
            severity=record.levelname,
            message=record.getMessage(),
            agent_name=getattr(record, "agent_name", "unknown"),
            tool_name=getattr(record, "tool_name", ""),
            latency_ms=getattr(record, "latency_ms", 0),
            token_count=getattr(record, "token_count", 0),
            model=getattr(record, "model", ""),
        )


class PostHogLogger:
    """
    Unified observability logger using PostHog.
    Handles both structured logging and product analytics.
    Tracks user interactions, LLM calls, agent performance, and system logs.
    """
    
    def __init__(self, api_key: Optional[str] = None, host: Optional[str] = None):
        self.api_key = api_key or os.getenv("POSTHOG_API_KEY")
        self.host = host or os.getenv("POSTHOG_HOST", "https://eu.posthog.com")
        self.enabled = HAS_POSTHOG and self.api_key
        self.client = None
        
        if self.enabled:
            self.client = Posthog(self.api_key, host=self.host)
    
    def capture_log_event(
        self,
        session_id: str,
        severity: str,
        message: str,
        agent_name: str = "unknown",
        tool_name: str = "",
        latency_ms: float = 0,
        token_count: int = 0,
        model: str = "",
    ) -> None:
        """Log a structured log entry to PostHog."""
        if not self.enabled:
            return
        
        try:
            self.client.capture(
                distinct_id=session_id,
                event="log_entry",
                properties={
                    "severity": severity,
                    "message": message,
                    "agent_name": agent_name,
                    "tool_name": tool_name,
                    "latency_ms": latency_ms,
                    "token_count": token_count,
                    "model": model,
                    "timestamp": int(time.time() * 1000),
                }
            )
        except Exception:
            # Fail silently - don't break agent if logging fails
            pass
    
    def capture_llm_call(
        self,
        session_id: str,
        model: str,
        input_tokens: int,
        output_tokens: int,
        latency_ms: float,
        agent_name: str = "unknown"
    ) -> None:
        """Log an LLM generation to PostHog."""
        if not self.enabled:
            return
        
        try:
            self.client.capture(
                distinct_id=session_id,
                event="llm_generation",
                properties={
                    "model": model,
                    "input_tokens": input_tokens,
                    "output_tokens": output_tokens,
                    "total_tokens": input_tokens + output_tokens,
                    "latency_ms": latency_ms,
                    "agent_name": agent_name,
                }
            )
        except Exception:
            pass
    
    def capture_tool_call(
        self,
        session_id: str,
        tool_name: str,
        success: bool,
        latency_ms: float,
        agent_name: str = "unknown"
    ) -> None:
        """Log a tool execution to PostHog."""
        if not self.enabled:
            return
        
        try:
            self.client.capture(
                distinct_id=session_id,
                event="tool_execution",
                properties={
                    "tool_name": tool_name,
                    "success": success,
                    "latency_ms": latency_ms,
                    "agent_name": agent_name,
                }
            )
        except Exception:
            pass
    
    def capture_agent_handoff(
        self,
        session_id: str,
        from_agent: str,
        to_agent: str,
        reason: str = ""
    ) -> None:
        """Log an agent handoff to PostHog."""
        if not self.enabled:
            return
        
        try:
            self.client.capture(
                distinct_id=session_id,
                event="agent_handoff",
                properties={
                    "from_agent": from_agent,
                    "to_agent": to_agent,
                    "reason": reason,
                }
            )
        except Exception:
            pass


# Global logger instance
posthog_logger = PostHogLogger()
posthog_handler = PostHogLoggingHandler(posthog_logger)


def setup_logger(name: str) -> logging.Logger:
    """
    Setup a logger with console and PostHog handlers.
    
    Args:
        name: Logger name (usually __name__)
        
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_handler.setFormatter(formatter)
    
    # Add handlers (avoid duplicates)
    if not logger.handlers:
        logger.addHandler(console_handler)
        logger.addHandler(posthog_handler)
    
    return logger


def log_tool_call(logger: logging.Logger, agent_name: str = "unknown"):
    """
    Decorator to automatically log tool calls with timing and error handling.
    
    Args:
        logger: Logger instance
        agent_name: Name of the agent using this tool
        
    Example:
        @log_tool_call(logger, "researcher")
        def search_web(query: str) -> dict:
            ...
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            tool_name = func.__name__
            session_id = kwargs.get('session_id', 'unknown')
            start_time = time.time()
            
            # Log start
            logger.info(
                f"Tool {tool_name} started",
                extra={
                    "agent_name": agent_name,
                    "tool_name": tool_name,
                    "session_id": session_id,
                    "latency_ms": 0,
                }
            )
            
            try:
                result = func(*args, **kwargs)
                latency_ms = int((time.time() - start_time) * 1000)
                
                # Log success
                logger.info(
                    f"Tool {tool_name} completed successfully",
                    extra={
                        "agent_name": agent_name,
                        "tool_name": tool_name,
                        "session_id": session_id,
                        "latency_ms": latency_ms,
                    }
                )
                
                # Also log to PostHog
                posthog_logger.capture_tool_call(
                    session_id=session_id,
                    tool_name=tool_name,
                    success=True,
                    latency_ms=latency_ms,
                    agent_name=agent_name
                )
                
                return result
                
            except Exception as e:
                latency_ms = int((time.time() - start_time) * 1000)
                
                # Log failure
                logger.error(
                    f"Tool {tool_name} failed: {str(e)}",
                    extra={
                        "agent_name": agent_name,
                        "tool_name": tool_name,
                        "session_id": session_id,
                        "latency_ms": latency_ms,
                    }
                )
                
                # Also log to PostHog
                posthog_logger.capture_tool_call(
                    session_id=session_id,
                    tool_name=tool_name,
                    success=False,
                    latency_ms=latency_ms,
                    agent_name=agent_name
                )
                
                raise
                
        return wrapper
    return decorator
