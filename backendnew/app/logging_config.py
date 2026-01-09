# backendnew/app/logging_config.py
import logging
import sys
import json
from datetime import datetime
from uuid import uuid4
from contextvars import ContextVar
from typing import Optional

# Context variable for correlation ID
correlation_id: ContextVar[Optional[str]] = ContextVar("correlation_id", default=None)


class CorrelationIdFilter(logging.Filter):
    """Add correlation ID to log records"""
    def filter(self, record):
        record.correlation_id = correlation_id.get() or "N/A"
        return True


class JSONFormatter(logging.Formatter):
    """Format logs as JSON for structured logging"""
    def format(self, record):
        log_dict = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "correlation_id": record.correlation_id if hasattr(record, 'correlation_id') else "N/A",
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        
        if record.exc_info:
            log_dict["exception"] = self.formatException(record.exc_info)
        
        return json.dumps(log_dict)


def get_correlation_id() -> str:
    """Get or create correlation ID for current context"""
    cid = correlation_id.get()
    if not cid:
        cid = str(uuid4())
        correlation_id.set(cid)
    return cid


def set_correlation_id(cid: str):
    """Set correlation ID for current context"""
    correlation_id.set(cid)


def configure_logging():
    fmt = "%(asctime)s %(levelname)s %(name)s: %(message)s"
    logging.basicConfig(level=logging.INFO, stream=sys.stdout, format=fmt)
    # reduce noisy libs if needed
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("chardet").setLevel(logging.WARNING)


def setup_logging():
    """Setup structured logging with correlation IDs"""
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    
    # Console handler with JSON formatting
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    
    # Add correlation ID filter
    correlation_filter = CorrelationIdFilter()
    console_handler.addFilter(correlation_filter)
    
    # Use JSON formatter for structured logging
    formatter = JSONFormatter()
    console_handler.setFormatter(formatter)
    
    # Remove existing handlers and add new one
    root_logger.handlers.clear()
    root_logger.addHandler(console_handler)
    
    # Reduce noisy libraries
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("chardet").setLevel(logging.WARNING)