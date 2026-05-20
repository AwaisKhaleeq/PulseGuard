import logging
import sys
from typing import Any, Dict
from datetime import datetime
import json

class JSONFormatter(logging.Formatter):
    """Custom JSON formatter for structured logging"""
    
    def format(self, record: logging.LogRecord) -> str:
        log_entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }
        
        # Add exception info if present
        if record.exc_info:
            log_entry["exception"] = self.formatException(record.exc_info)
        
        # Add extra fields if present
        if hasattr(record, 'extra_fields'):
            log_entry.update(record.extra_fields)
        
        return json.dumps(log_entry, ensure_ascii=False)

def setup_logging(log_level: str = "INFO", log_format: str = "json") -> None:
    """Setup application logging configuration"""
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_level.upper()))
    
    # Remove existing handlers
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # Create console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(getattr(logging, log_level.upper()))
    
    # Set formatter
    if log_format == "json":
        formatter = JSONFormatter()
    else:
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
    
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)
    
    # Configure specific loggers
    logging.getLogger("uvicorn").setLevel(logging.INFO)
    logging.getLogger("uvicorn.access").setLevel(logging.INFO)
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    logging.getLogger("sqlalchemy.pool").setLevel(logging.WARNING)

def get_logger(name: str) -> logging.Logger:
    """Get a logger instance"""
    return logging.getLogger(name)

class LoggerMixin:
    """Mixin class to add logging capabilities to any class"""
    
    @property
    def logger(self) -> logging.Logger:
        return get_logger(self.__class__.__name__)

def log_api_request(logger: logging.Logger, method: str, path: str, user: str = None, **kwargs):
    """Log API request with structured data"""
    extra_fields = {
        "type": "api_request",
        "method": method,
        "path": path,
        "user": user,
        **kwargs
    }
    logger.info(f"API Request: {method} {path}", extra={"extra_fields": extra_fields})

def log_api_response(logger: logging.Logger, method: str, path: str, status_code: int, duration_ms: float, **kwargs):
    """Log API response with structured data"""
    extra_fields = {
        "type": "api_response",
        "method": method,
        "path": path,
        "status_code": status_code,
        "duration_ms": duration_ms,
        **kwargs
    }
    logger.info(f"API Response: {method} {path} - {status_code} ({duration_ms}ms)", extra={"extra_fields": extra_fields})

def log_business_event(logger: logging.Logger, event_type: str, description: str, **kwargs):
    """Log business events with structured data"""
    extra_fields = {
        "type": "business_event",
        "event_type": event_type,
        **kwargs
    }
    logger.info(f"Business Event: {description}", extra={"extra_fields": extra_fields})

def log_error(logger: logging.Logger, error: Exception, context: str = None, **kwargs):
    """Log errors with structured data"""
    extra_fields = {
        "type": "error",
        "error_type": type(error).__name__,
        "context": context,
        **kwargs
    }
    logger.error(f"Error: {str(error)}", extra={"extra_fields": extra_fields}, exc_info=True)

