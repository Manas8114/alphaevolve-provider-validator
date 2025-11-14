"""
Structured logging for the healthcare provider validation system.
"""

import logging
import json
import sys
from datetime import datetime
from typing import Any, Dict, Optional
from pathlib import Path

from ..core.config import config


class StructuredFormatter(logging.Formatter):
    """Custom formatter for structured JSON logging."""
    
    def format(self, record: logging.LogRecord) -> str:
        """Format log record as structured JSON."""
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno
        }
        
        # Add extra fields if present
        if hasattr(record, 'agent_id'):
            log_entry['agent_id'] = record.agent_id
        if hasattr(record, 'task_id'):
            log_entry['task_id'] = record.task_id
        if hasattr(record, 'provider_id'):
            log_entry['provider_id'] = record.provider_id
        if hasattr(record, 'execution_time'):
            log_entry['execution_time'] = record.execution_time
        
        # Add exception info if present
        if record.exc_info:
            log_entry['exception'] = self.formatException(record.exc_info)
        
        return json.dumps(log_entry, ensure_ascii=False)


class AgentFilter(logging.Filter):
    """Filter to add agent context to log records."""
    
    def __init__(self, agent_id: Optional[str] = None):
        super().__init__()
        self.agent_id = agent_id
    
    def filter(self, record: logging.LogRecord) -> bool:
        """Add agent context to log record."""
        if self.agent_id:
            record.agent_id = self.agent_id
        return True


def get_logger(name: str, agent_id: Optional[str] = None) -> logging.Logger:
    """
    Get a configured logger with structured formatting.
    
    Args:
        name: Logger name
        agent_id: Optional agent ID for context
        
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    
    # Avoid duplicate handlers
    if logger.handlers:
        return logger
    
    # Set log level
    log_level = getattr(logging, config.log_level.upper(), logging.INFO)
    logger.setLevel(log_level)
    
    # Console handler with structured formatting
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(StructuredFormatter())
    console_handler.addFilter(AgentFilter(agent_id))
    logger.addHandler(console_handler)
    
    # File handler for persistent logging
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)
    
    file_handler = logging.FileHandler(
        log_dir / f"{name.replace('.', '_')}.log",
        encoding='utf-8'
    )
    file_handler.setFormatter(StructuredFormatter())
    file_handler.addFilter(AgentFilter(agent_id))
    logger.addHandler(file_handler)
    
    # Prevent propagation to root logger
    logger.propagate = False
    
    return logger


def log_agent_event(logger: logging.Logger, event_type: str, data: Dict[str, Any]):
    """
    Log an agent event with structured data.
    
    Args:
        logger: Logger instance
        event_type: Type of event
        data: Event data
    """
    logger.info(f"Agent event: {event_type}", extra={
        'event_type': event_type,
        'event_data': data
    })


def log_validation_result(logger: logging.Logger, provider_id: str, 
                         field: str, confidence: float, is_valid: bool):
    """
    Log a validation result.
    
    Args:
        logger: Logger instance
        provider_id: Provider identifier
        field: Validated field
        confidence: Confidence score
        is_valid: Whether validation passed
    """
    logger.info(f"Validation result for {field}", extra={
        'provider_id': provider_id,
        'field': field,
        'confidence': confidence,
        'is_valid': is_valid,
        'validation_result': 'passed' if is_valid else 'failed'
    })


def log_api_call(logger: logging.Logger, service: str, endpoint: str, 
                  status_code: int, response_time: float):
    """
    Log an API call with performance metrics.
    
    Args:
        logger: Logger instance
        service: API service name
        endpoint: API endpoint
        status_code: HTTP status code
        response_time: Response time in seconds
    """
    logger.info(f"API call to {service}", extra={
        'service': service,
        'endpoint': endpoint,
        'status_code': status_code,
        'response_time': response_time,
        'api_call': True
    })


def log_error(logger: logging.Logger, error: Exception, context: Dict[str, Any]):
    """
    Log an error with context.
    
    Args:
        logger: Logger instance
        error: Exception that occurred
        context: Additional context data
    """
    logger.error(f"Error occurred: {str(error)}", extra={
        'error_type': type(error).__name__,
        'error_message': str(error),
        'context': context
    }, exc_info=True)
