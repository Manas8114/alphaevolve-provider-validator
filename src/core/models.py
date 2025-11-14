"""
Pydantic data models for the healthcare provider validation system.
"""

from datetime import datetime
from typing import Optional, List, Dict, Any, Union
from pydantic import BaseModel, Field, validator
from enum import Enum

from .enums import (
    AgentStatus, ValidationStatus, Priority, DataSource, 
    ValidationField, ConfidenceLevel, ErrorType
)


class Address(BaseModel):
    """Provider address information."""
    street: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    country: str = "US"
    
    @validator('zip_code')
    def validate_zip_code(cls, v):
        if v and not v.replace('-', '').isdigit():
            raise ValueError('Invalid ZIP code format')
        return v


class ContactInfo(BaseModel):
    """Provider contact information."""
    phone: Optional[str] = None
    email: Optional[str] = None
    website: Optional[str] = None
    
    @validator('phone')
    def validate_phone(cls, v):
        if v and not v.replace('(', '').replace(')', '').replace('-', '').replace(' ', '').replace('+', '').isdigit():
            raise ValueError('Invalid phone number format')
        return v
    
    @validator('email')
    def validate_email(cls, v):
        if v and '@' not in v:
            raise ValueError('Invalid email format')
        return v


class ValidationResult(BaseModel):
    """Result of validating a specific field."""
    field: ValidationField
    is_valid: bool
    confidence_score: float = Field(ge=0.0, le=1.0)
    confidence_level: ConfidenceLevel
    original_value: Optional[str] = None
    validated_value: Optional[str] = None
    sources: List[DataSource] = []
    errors: List[str] = []
    warnings: List[str] = []
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    
    @validator('confidence_level', always=True)
    def set_confidence_level(cls, v, values):
        score = values.get('confidence_score', 0.0)
        if score <= 0.2:
            return ConfidenceLevel.VERY_LOW
        elif score <= 0.4:
            return ConfidenceLevel.LOW
        elif score <= 0.6:
            return ConfidenceLevel.MEDIUM
        elif score <= 0.8:
            return ConfidenceLevel.HIGH
        else:
            return ConfidenceLevel.VERY_HIGH


class Provider(BaseModel):
    """Healthcare provider information."""
    id: Optional[str] = None
    name: str
    npi: Optional[str] = None
    specialty: Optional[str] = None
    credentials: Optional[str] = None
    license_number: Optional[str] = None
    address: Optional[Address] = None
    contact: Optional[ContactInfo] = None
    hospital_affiliation: Optional[str] = None
    board_certifications: List[str] = []
    
    # Validation metadata
    validation_status: ValidationStatus = ValidationStatus.PENDING
    overall_confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    validation_results: Dict[ValidationField, ValidationResult] = {}
    last_updated: datetime = Field(default_factory=datetime.utcnow)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    @validator('npi')
    def validate_npi(cls, v):
        if v and (len(v) != 10 or not v.isdigit()):
            raise ValueError('NPI must be 10 digits')
        return v


class AgentMetrics(BaseModel):
    """Metrics for agent performance."""
    agent_id: str
    agent_type: str
    start_time: datetime
    end_time: Optional[datetime] = None
    status: AgentStatus
    providers_processed: int = 0
    successful_validations: int = 0
    failed_validations: int = 0
    api_calls_made: int = 0
    errors_encountered: int = 0
    execution_time_seconds: Optional[float] = None
    
    @property
    def success_rate(self) -> float:
        """Calculate success rate as percentage."""
        total = self.successful_validations + self.failed_validations
        return (self.successful_validations / total * 100) if total > 0 else 0.0


class ValidationTask(BaseModel):
    """Task for agent execution."""
    task_id: str
    provider_id: str
    agent_type: str
    priority: Priority = Priority.NORMAL
    fields_to_validate: List[ValidationField]
    created_at: datetime = Field(default_factory=datetime.utcnow)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    status: AgentStatus = AgentStatus.IDLE
    retry_count: int = 0
    max_retries: int = 3
    metadata: Dict[str, Any] = {}


class SystemMetrics(BaseModel):
    """Overall system performance metrics."""
    total_providers: int = 0
    validated_providers: int = 0
    flagged_providers: int = 0
    average_confidence: float = 0.0
    processing_speed: float = 0.0  # providers per minute
    total_errors: int = 0
    api_call_efficiency: float = 0.0  # average calls per provider
    uptime_seconds: float = 0.0
    last_updated: datetime = Field(default_factory=datetime.utcnow)


class AuditLog(BaseModel):
    """Audit log entry for tracking changes."""
    log_id: str
    provider_id: str
    action: str
    field_changed: Optional[ValidationField] = None
    old_value: Optional[str] = None
    new_value: Optional[str] = None
    agent_id: str
    confidence_score: Optional[float] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: Dict[str, Any] = {}


class ValidationReport(BaseModel):
    """Comprehensive validation report."""
    report_id: str
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    total_providers: int
    validation_summary: Dict[ValidationStatus, int]
    confidence_distribution: Dict[ConfidenceLevel, int]
    field_accuracy: Dict[ValidationField, float]
    top_errors: List[Dict[str, Any]]
    recommendations: List[str]
    processing_time_seconds: float
    agent_performance: List[AgentMetrics]
