"""
Custom exception classes for the healthcare provider validation system.
"""

from typing import Optional, Dict, Any


class ValidationError(Exception):
    """Base exception for validation errors."""
    
    def __init__(self, message: str, field: Optional[str] = None, 
                 error_type: Optional[str] = None, details: Optional[Dict[str, Any]] = None):
        super().__init__(message)
        self.message = message
        self.field = field
        self.error_type = error_type
        self.details = details or {}


class AgentError(ValidationError):
    """Exception raised when an agent fails to execute."""
    pass


class DataSourceError(ValidationError):
    """Exception raised when a data source is unavailable or returns invalid data."""
    pass


class ConfigurationError(ValidationError):
    """Exception raised when system configuration is invalid."""
    pass


class DatabaseError(ValidationError):
    """Exception raised when database operations fail."""
    pass


class APIError(ValidationError):
    """Exception raised when external API calls fail."""
    
    def __init__(self, message: str, status_code: Optional[int] = None, 
                 response_data: Optional[Dict[str, Any]] = None, **kwargs):
        super().__init__(message, **kwargs)
        self.status_code = status_code
        self.response_data = response_data or {}


class RateLimitError(APIError):
    """Exception raised when API rate limits are exceeded."""
    pass


class ValidationTimeoutError(ValidationError):
    """Exception raised when validation operations timeout."""
    pass


class InsufficientDataError(ValidationError):
    """Exception raised when there's insufficient data to perform validation."""
    pass


class ConfidenceError(ValidationError):
    """Exception raised when confidence scoring fails."""
    pass
