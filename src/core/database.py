"""
Database management for the healthcare provider validation system.
"""

import asyncio
from datetime import datetime
from typing import List, Optional, Dict, Any
from sqlalchemy import create_engine, Column, String, Integer, Float, DateTime, Text, Boolean, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.dialects.postgresql import UUID
import uuid

from .config import config
from .models import Provider, ValidationResult, AgentMetrics, AuditLog
from .enums import ValidationStatus, AgentStatus


Base = declarative_base()


class ProviderDB(Base):
    """Database model for providers."""
    __tablename__ = "providers"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    npi = Column(String, unique=True, index=True)
    specialty = Column(String)
    credentials = Column(String)
    license_number = Column(String)
    
    # Address fields
    street = Column(String)
    city = Column(String)
    state = Column(String)
    zip_code = Column(String)
    country = Column(String, default="US")
    
    # Contact fields
    phone = Column(String)
    email = Column(String)
    website = Column(String)
    
    # Additional fields
    hospital_affiliation = Column(String)
    board_certifications = Column(JSON)
    
    # Validation metadata
    validation_status = Column(String, default=ValidationStatus.PENDING.value)
    overall_confidence = Column(Float, default=0.0)
    validation_results = Column(JSON)
    last_updated = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)


class ValidationResultDB(Base):
    """Database model for validation results."""
    __tablename__ = "validation_results"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    provider_id = Column(String, nullable=False, index=True)
    field = Column(String, nullable=False)
    is_valid = Column(Boolean, nullable=False)
    confidence_score = Column(Float, nullable=False)
    confidence_level = Column(String, nullable=False)
    original_value = Column(Text)
    validated_value = Column(Text)
    sources = Column(JSON)
    errors = Column(JSON)
    warnings = Column(JSON)
    timestamp = Column(DateTime, default=datetime.utcnow)


class AgentMetricsDB(Base):
    """Database model for agent metrics."""
    __tablename__ = "agent_metrics"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    agent_id = Column(String, nullable=False, index=True)
    agent_type = Column(String, nullable=False)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime)
    status = Column(String, nullable=False)
    providers_processed = Column(Integer, default=0)
    successful_validations = Column(Integer, default=0)
    failed_validations = Column(Integer, default=0)
    api_calls_made = Column(Integer, default=0)
    errors_encountered = Column(Integer, default=0)
    execution_time_seconds = Column(Float)


class AuditLogDB(Base):
    """Database model for audit logs."""
    __tablename__ = "audit_logs"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    provider_id = Column(String, nullable=False, index=True)
    action = Column(String, nullable=False)
    field_changed = Column(String)
    old_value = Column(Text)
    new_value = Column(Text)
    agent_id = Column(String, nullable=False)
    confidence_score = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow)
    log_metadata = Column(JSON)


class SourceReliabilityDB(Base):
    """Database model for source reliability tracking."""
    __tablename__ = "source_reliability"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    source_name = Column(String, nullable=False, unique=True, index=True)
    reliability_score = Column(Float, nullable=False, default=0.5)
    total_validations = Column(Integer, default=0)
    successful_validations = Column(Integer, default=0)
    last_updated = Column(DateTime, default=datetime.utcnow)
    confidence_history = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.utcnow)


class DatabaseManager:
    """Database manager for handling all database operations."""
    
    def __init__(self):
        self.engine = create_engine(
            config.database_url,
            pool_size=config.database_pool_size,
            max_overflow=config.database_max_overflow,
            echo=config.debug
        )
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        self._create_tables()
    
    def _create_tables(self):
        """Create all database tables."""
        Base.metadata.create_all(bind=self.engine)
    
    def get_session(self) -> Session:
        """Get a database session. IMPORTANT: Must be used with try/finally or context manager."""
        return self.SessionLocal()
    
    async def create_provider(self, provider: Provider) -> str:
        """Create a new provider in the database."""
        session = self.get_session()
        try:
            db_provider = ProviderDB(
                name=provider.name,
                npi=provider.npi,
                specialty=provider.specialty,
                credentials=provider.credentials,
                license_number=provider.license_number,
                street=provider.address.street if provider.address else None,
                city=provider.address.city if provider.address else None,
                state=provider.address.state if provider.address else None,
                zip_code=provider.address.zip_code if provider.address else None,
                country=provider.address.country if provider.address else "US",
                phone=provider.contact.phone if provider.contact else None,
                email=provider.contact.email if provider.contact else None,
                website=provider.contact.website if provider.contact else None,
                hospital_affiliation=provider.hospital_affiliation,
                board_certifications=provider.board_certifications,
                validation_status=provider.validation_status.value,
                overall_confidence=provider.overall_confidence,
                validation_results=provider.validation_results
            )
            session.add(db_provider)
            session.commit()
            session.refresh(db_provider)
            return db_provider.id
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    
    async def get_provider(self, provider_id: str) -> Optional[Provider]:
        """Get a provider by ID."""
        session = self.get_session()
        try:
            db_provider = session.query(ProviderDB).filter(ProviderDB.id == provider_id).first()
            if not db_provider:
                return None
            
            return self._db_to_provider(db_provider)
        finally:
            session.close()
    
    async def update_provider(self, provider_id: str, updates: Dict[str, Any]) -> bool:
        """Update a provider with new data."""
        session = self.get_session()
        try:
            db_provider = session.query(ProviderDB).filter(ProviderDB.id == provider_id).first()
            if not db_provider:
                return False
            
            for key, value in updates.items():
                if hasattr(db_provider, key):
                    setattr(db_provider, key, value)
            
            db_provider.last_updated = datetime.utcnow()
            session.commit()
            return True
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    
    async def get_providers_by_status(self, status: ValidationStatus) -> List[Provider]:
        """Get all providers with a specific validation status."""
        session = self.get_session()
        try:
            db_providers = session.query(ProviderDB).filter(
                ProviderDB.validation_status == status.value
            ).all()
            return [self._db_to_provider(p) for p in db_providers]
        finally:
            session.close()
    
    async def save_validation_result(self, provider_id: str, result: ValidationResult) -> str:
        """Save a validation result to the database."""
        session = self.get_session()
        try:
            db_result = ValidationResultDB(
                provider_id=provider_id,
                field=result.field.value,
                is_valid=result.is_valid,
                confidence_score=result.confidence_score,
                confidence_level=result.confidence_level.value,
                original_value=result.original_value,
                validated_value=result.validated_value,
                sources=[s.value for s in result.sources],
                errors=result.errors,
                warnings=result.warnings,
                timestamp=result.timestamp
            )
            session.add(db_result)
            session.commit()
            session.refresh(db_result)
            return db_result.id
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    
    async def save_agent_metrics(self, metrics: AgentMetrics) -> str:
        """Save agent metrics to the database."""
        session = self.get_session()
        try:
            db_metrics = AgentMetricsDB(
                agent_id=metrics.agent_id,
                agent_type=metrics.agent_type,
                start_time=metrics.start_time,
                end_time=metrics.end_time,
                status=metrics.status.value,
                providers_processed=metrics.providers_processed,
                successful_validations=metrics.successful_validations,
                failed_validations=metrics.failed_validations,
                api_calls_made=metrics.api_calls_made,
                errors_encountered=metrics.errors_encountered,
                execution_time_seconds=metrics.execution_time_seconds
            )
            session.add(db_metrics)
            session.commit()
            session.refresh(db_metrics)
            return db_metrics.id
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    
    async def save_audit_log(self, log: AuditLog) -> str:
        """Save an audit log entry."""
        session = self.get_session()
        try:
            db_log = AuditLogDB(
                provider_id=log.provider_id,
                action=log.action,
                field_changed=log.field_changed.value if log.field_changed else None,
                old_value=log.old_value,
                new_value=log.new_value,
                agent_id=log.agent_id,
                confidence_score=log.confidence_score,
                timestamp=log.timestamp,
                log_metadata=log.metadata
            )
            session.add(db_log)
            session.commit()
            session.refresh(db_log)
            return db_log.id
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    
    # Source Reliability Methods
    async def get_source_reliability(self, source_name: str) -> Optional[Dict[str, Any]]:
        """Get source reliability data."""
        session = self.get_session()
        try:
            db_source = session.query(SourceReliabilityDB).filter(
                SourceReliabilityDB.source_name == source_name
            ).first()
            
            if not db_source:
                return None
            
            return {
                "source_name": db_source.source_name,
                "reliability_score": db_source.reliability_score,
                "total_validations": db_source.total_validations,
                "successful_validations": db_source.successful_validations,
                "last_updated": db_source.last_updated,
                "confidence_history": db_source.confidence_history or [],
                "created_at": db_source.created_at
            }
        finally:
            session.close()
    
    async def update_source_reliability(self, source_name: str, was_accurate: bool, 
                                      confidence_score: float) -> bool:
        """Update source reliability with new validation result."""
        session = self.get_session()
        try:
            db_source = session.query(SourceReliabilityDB).filter(
                SourceReliabilityDB.source_name == source_name
            ).first()
            
            if not db_source:
                # Create new source record
                db_source = SourceReliabilityDB(
                    source_name=source_name,
                    reliability_score=0.5,  # Start with neutral score
                    total_validations=0,
                    successful_validations=0,
                    confidence_history=[]
                )
                session.add(db_source)
            
            # Update counters
            db_source.total_validations += 1
            if was_accurate:
                db_source.successful_validations += 1
            
            # Calculate new reliability using exponential moving average
            alpha = 0.3  # Learning rate
            current_accuracy = db_source.successful_validations / db_source.total_validations
            new_reliability = (1 - alpha) * db_source.reliability_score + alpha * current_accuracy
            
            db_source.reliability_score = new_reliability
            db_source.last_updated = datetime.utcnow()
            
            # Update confidence history (keep last 100 entries)
            history = db_source.confidence_history or []
            history.append({
                "timestamp": datetime.utcnow().isoformat(),
                "confidence": confidence_score,
                "was_accurate": was_accurate,
                "reliability_score": new_reliability
            })
            
            # Keep only last 100 entries
            if len(history) > 100:
                history = history[-100:]
            
            db_source.confidence_history = history
            
            session.commit()
            return True
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    
    async def get_all_source_reliabilities(self) -> List[Dict[str, Any]]:
        """Get all source reliability data."""
        session = self.get_session()
        try:
            db_sources = session.query(SourceReliabilityDB).all()
            
            return [
                {
                    "source_name": source.source_name,
                    "reliability_score": source.reliability_score,
                    "total_validations": source.total_validations,
                    "successful_validations": source.successful_validations,
                    "success_rate": source.successful_validations / source.total_validations if source.total_validations > 0 else 0,
                    "last_updated": source.last_updated,
                    "created_at": source.created_at
                }
                for source in db_sources
            ]
        finally:
            session.close()
    
    def _db_to_provider(self, db_provider: ProviderDB) -> Provider:
        """Convert database model to Pydantic model."""
        from .models import Address, ContactInfo
        
        address = Address(
            street=db_provider.street,
            city=db_provider.city,
            state=db_provider.state,
            zip_code=db_provider.zip_code,
            country=db_provider.country
        ) if any([db_provider.street, db_provider.city, db_provider.state, db_provider.zip_code]) else None
        
        contact = ContactInfo(
            phone=db_provider.phone,
            email=db_provider.email,
            website=db_provider.website
        ) if any([db_provider.phone, db_provider.email, db_provider.website]) else None
        
        return Provider(
            id=db_provider.id,
            name=db_provider.name,
            npi=db_provider.npi,
            specialty=db_provider.specialty,
            credentials=db_provider.credentials,
            license_number=db_provider.license_number,
            address=address,
            contact=contact,
            hospital_affiliation=db_provider.hospital_affiliation,
            board_certifications=db_provider.board_certifications or [],
            validation_status=ValidationStatus(db_provider.validation_status),
            overall_confidence=db_provider.overall_confidence,
            validation_results=db_provider.validation_results or {},
            last_updated=db_provider.last_updated,
            created_at=db_provider.created_at
        )