"""
Enumerations for system status codes, priorities, and validation states.
"""

from enum import Enum, IntEnum


class AgentStatus(Enum):
    """Status of agent execution."""
    IDLE = "idle"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"


class ValidationStatus(Enum):
    """Status of provider validation."""
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    VALIDATED = "validated"
    FLAGGED = "flagged"
    ERROR = "error"


class Priority(IntEnum):
    """Task priority levels."""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    CRITICAL = 4


class DataSource(Enum):
    """Sources of provider data."""
    NPI_REGISTRY = "npi_registry"
    CMS_DIRECTORY = "cms_directory"
    STATE_BOARD = "state_board"
    HOSPITAL_AFFILIATION = "hospital_affiliation"
    WEB_SCRAPING = "web_scraping"
    MANUAL_ENTRY = "manual_entry"


class ValidationField(Enum):
    """Fields that can be validated."""
    NAME = "name"
    NPI = "npi"
    ADDRESS = "address"
    PHONE = "phone"
    EMAIL = "email"
    WEBSITE = "website"
    SPECIALTY = "specialty"
    LICENSE_NUMBER = "license_number"
    HOSPITAL_AFFILIATION = "hospital_affiliation"


class ConfidenceLevel(Enum):
    """Confidence levels for validation results."""
    VERY_LOW = "very_low"      # 0-20%
    LOW = "low"              # 21-40%
    MEDIUM = "medium"        # 41-60%
    HIGH = "high"            # 61-80%
    VERY_HIGH = "very_high"  # 81-100%


class ErrorType(Enum):
    """Types of validation errors."""
    MISSING_DATA = "missing_data"
    INVALID_FORMAT = "invalid_format"
    OUTDATED_INFO = "outdated_info"
    INCONSISTENT_DATA = "inconsistent_data"
    SUSPICIOUS_PATTERN = "suspicious_pattern"
    API_ERROR = "api_error"
    NETWORK_ERROR = "network_error"
