"""
Directory Management Agent for database operations and audit trails.
"""

import asyncio
import json
from datetime import datetime
from typing import List, Dict, Any, Optional
from uuid import uuid4

from .base_agent import BaseAgent
from ..core.models import Provider, ValidationResult, ValidationTask, AuditLog, ValidationReport
from ..core.enums import ValidationStatus, AgentStatus
from ..core.exceptions import DatabaseError, ValidationError
from ..core.database import DatabaseManager
from ..utils.logger import get_logger


class DirectoryManager(BaseAgent):
    """
    Directory Management Agent for database operations and audit trails.
    
    Features:
    - Transactional updates with rollback
    - Audit trail generation
    - Change tracking & versioning
    - Smart report generation
    - Alert routing system
    """
    
    def __init__(self):
        super().__init__("directory_manager", max_retries=3, timeout=300)
        
        self.db_manager = DatabaseManager()
        self.audit_logs: List[AuditLog] = []
        
        self.logger.info("Directory Manager initialized")
    
    async def execute(self, task: ValidationTask) -> Dict[str, Any]:
        """
        Execute directory management task.
        
        Args:
            task: Validation task to execute
            
        Returns:
            Directory management results
        """
        self.logger.info(f"Executing directory management task {task.task_id}")
        
        # Get provider data
        provider = await self._get_provider(task.provider_id)
        if not provider:
            raise ValidationError(f"Provider {task.provider_id} not found")
        
        # Perform directory management operations
        results = await self._manage_provider_directory(provider, task)
        
        return {
            "task_id": task.task_id,
            "provider_id": task.provider_id,
            "results": results,
            "status": "completed"
        }
    
    async def validate_provider(self, provider: Provider) -> List[ValidationResult]:
        """
        Manage provider in directory.
        
        Args:
            provider: Provider to manage
            
        Returns:
            List of management results
        """
        self.logger.info(f"Managing provider {provider.id} in directory")
        
        results = []
        
        # Update provider in database
        try:
            await self._update_provider_in_database(provider)
            
            # Create success result
            success_result = ValidationResult(
                field=ValidationField.DIRECTORY_UPDATE,
                is_valid=True,
                confidence_score=1.0,
                confidence_level=ConfidenceLevel.VERY_HIGH,
                original_value="pending",
                validated_value="updated",
                sources=[DataSource.MANUAL_ENTRY],
                errors=[],
                warnings=[]
            )
            results.append(success_result)
            
        except Exception as e:
            self.logger.error(f"Error updating provider {provider.id}: {e}")
            
            # Create error result
            error_result = ValidationResult(
                field=ValidationField.DIRECTORY_UPDATE,
                is_valid=False,
                confidence_score=0.0,
                confidence_level=ConfidenceLevel.VERY_LOW,
                original_value="pending",
                validated_value=None,
                sources=[],
                errors=[str(e)],
                warnings=[]
            )
            results.append(error_result)
        
        return results
    
    async def _manage_provider_directory(self, provider: Provider, task: ValidationTask) -> Dict[str, Any]:
        """
        Manage provider in directory.
        
        Args:
            provider: Provider to manage
            task: Management task
            
        Returns:
            Management results
        """
        results = {
            "provider_id": provider.id,
            "operations_performed": [],
            "audit_logs": [],
            "status": "completed"
        }
        
        try:
            # Start transaction
            await self._start_transaction(provider.id)
            
            # Update provider status
            await self._update_provider_status(provider)
            results["operations_performed"].append("status_updated")
            
            # Update validation results
            await self._update_validation_results(provider)
            results["operations_performed"].append("validation_results_updated")
            
            # Generate audit logs
            audit_logs = await self._generate_audit_logs(provider, task)
            results["audit_logs"] = [log.dict() for log in audit_logs]
            
            # Commit transaction
            await self._commit_transaction(provider.id)
            
            # Generate alerts if needed
            alerts = await self._generate_alerts(provider)
            results["alerts"] = alerts
            
        except Exception as e:
            # Rollback transaction
            await self._rollback_transaction(provider.id)
            results["status"] = "failed"
            results["error"] = str(e)
            self.logger.error(f"Directory management failed for provider {provider.id}: {e}")
        
        return results
    
    async def _update_provider_in_database(self, provider: Provider) -> bool:
        """
        Update provider in database.
        
        Args:
            provider: Provider to update
            
        Returns:
            True if successful
        """
        try:
            # Check if provider exists
            existing_provider = await self.db_manager.get_provider(provider.id)
            
            if existing_provider:
                # Update existing provider
                updates = {
                    "validation_status": provider.validation_status.value,
                    "overall_confidence": provider.overall_confidence,
                    "validation_results": {k.value: v.dict() for k, v in provider.validation_results.items()},
                    "last_updated": datetime.utcnow()
                }
                
                success = await self.db_manager.update_provider(provider.id, updates)
                if success:
                    self.logger.info(f"Updated provider {provider.id} in database")
                else:
                    raise DatabaseError(f"Failed to update provider {provider.id}")
            else:
                # Create new provider
                provider_id = await self.db_manager.create_provider(provider)
                self.logger.info(f"Created new provider {provider_id} in database")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Database update failed for provider {provider.id}: {e}")
            raise DatabaseError(f"Database update failed: {e}")
    
    async def _start_transaction(self, provider_id: str):
        """Start a database transaction."""
        self.logger.debug(f"Starting transaction for provider {provider_id}")
        # In a real implementation, this would start a database transaction
    
    async def _commit_transaction(self, provider_id: str):
        """Commit a database transaction."""
        self.logger.debug(f"Committing transaction for provider {provider_id}")
        # In a real implementation, this would commit the transaction
    
    async def _rollback_transaction(self, provider_id: str):
        """Rollback a database transaction."""
        self.logger.debug(f"Rolling back transaction for provider {provider_id}")
        # In a real implementation, this would rollback the transaction
    
    async def _update_provider_status(self, provider: Provider):
        """Update provider validation status."""
        # Calculate overall status based on validation results
        if not provider.validation_results:
            status = ValidationStatus.PENDING
        else:
            # Check if all validations passed
            all_valid = all(result.is_valid for result in provider.validation_results.values())
            if all_valid:
                status = ValidationStatus.VALIDATED
            else:
                status = ValidationStatus.FLAGGED
        
        provider.validation_status = status
        self.logger.info(f"Updated provider {provider.id} status to {status.value}")
    
    async def _update_validation_results(self, provider: Provider):
        """Update validation results in database."""
        for field, result in provider.validation_results.items():
            try:
                await self.db_manager.save_validation_result(provider.id, result)
                self.logger.debug(f"Saved validation result for {field.value}")
            except Exception as e:
                self.logger.error(f"Failed to save validation result for {field.value}: {e}")
    
    async def _generate_audit_logs(self, provider: Provider, task: ValidationTask) -> List[AuditLog]:
        """
        Generate audit logs for provider changes.
        
        Args:
            provider: Provider being updated
            task: Task being executed
            
        Returns:
            List of audit log entries
        """
        audit_logs = []
        
        # Log the overall update
        main_log = AuditLog(
            log_id=str(uuid4()),
            provider_id=provider.id,
            action="provider_updated",
            agent_id=self.agent_id,
            confidence_score=provider.overall_confidence,
            timestamp=datetime.utcnow(),
            metadata={
                "task_id": task.task_id,
                "validation_status": provider.validation_status.value,
                "fields_updated": list(provider.validation_results.keys())
            }
        )
        audit_logs.append(main_log)
        
        # Log individual field changes
        for field, result in provider.validation_results.items():
            if result.original_value != result.validated_value:
                field_log = AuditLog(
                    log_id=str(uuid4()),
                    provider_id=provider.id,
                    action="field_updated",
                    field_changed=field,
                    old_value=result.original_value,
                    new_value=result.validated_value,
                    agent_id=self.agent_id,
                    confidence_score=result.confidence_score,
                    timestamp=datetime.utcnow(),
                    metadata={
                        "task_id": task.task_id,
                        "sources": [s.value for s in result.sources],
                        "errors": result.errors,
                        "warnings": result.warnings
                    }
                )
                audit_logs.append(field_log)
        
        # Save audit logs to database
        for log in audit_logs:
            try:
                await self.db_manager.save_audit_log(log)
            except Exception as e:
                self.logger.error(f"Failed to save audit log: {e}")
        
        return audit_logs
    
    async def _generate_alerts(self, provider: Provider) -> List[Dict[str, Any]]:
        """
        Generate alerts based on provider status.
        
        Args:
            provider: Provider to analyze
            
        Returns:
            List of alerts
        """
        alerts = []
        
        # Check for low confidence
        if provider.overall_confidence < 0.5:
            alerts.append({
                "type": "low_confidence",
                "severity": "medium",
                "message": f"Provider {provider.id} has low confidence score ({provider.overall_confidence:.2f})",
                "provider_id": provider.id,
                "timestamp": datetime.utcnow()
            })
        
        # Check for validation errors
        error_count = sum(len(result.errors) for result in provider.validation_results.values())
        if error_count > 3:
            alerts.append({
                "type": "high_error_count",
                "severity": "high",
                "message": f"Provider {provider.id} has {error_count} validation errors",
                "provider_id": provider.id,
                "timestamp": datetime.utcnow()
            })
        
        # Check for flagged status
        if provider.validation_status == ValidationStatus.FLAGGED:
            alerts.append({
                "type": "flagged_provider",
                "severity": "high",
                "message": f"Provider {provider.id} has been flagged for review",
                "provider_id": provider.id,
                "timestamp": datetime.utcnow()
            })
        
        return alerts
    
    async def generate_validation_report(self, provider_ids: List[str]) -> ValidationReport:
        """
        Generate a comprehensive validation report.
        
        Args:
            provider_ids: List of provider IDs to include in report
            
        Returns:
            Validation report
        """
        self.logger.info(f"Generating validation report for {len(provider_ids)} providers")
        
        # Get all providers
        providers = []
        for provider_id in provider_ids:
            provider = await self._get_provider(provider_id)
            if provider:
                providers.append(provider)
        
        # Calculate summary statistics
        total_providers = len(providers)
        validated_count = sum(1 for p in providers if p.validation_status == ValidationStatus.VALIDATED)
        flagged_count = sum(1 for p in providers if p.validation_status == ValidationStatus.FLAGGED)
        
        # Calculate confidence distribution
        confidence_scores = [p.overall_confidence for p in providers if p.overall_confidence > 0]
        confidence_distribution = {
            "very_low": sum(1 for score in confidence_scores if score <= 0.2),
            "low": sum(1 for score in confidence_scores if 0.2 < score <= 0.4),
            "medium": sum(1 for score in confidence_scores if 0.4 < score <= 0.6),
            "high": sum(1 for score in confidence_scores if 0.6 < score <= 0.8),
            "very_high": sum(1 for score in confidence_scores if score > 0.8)
        }
        
        # Calculate field accuracy
        field_accuracy = {}
        for field in ValidationField:
            field_results = []
            for provider in providers:
                if field in provider.validation_results:
                    result = provider.validation_results[field]
                    field_results.append(result.confidence_score)
            
            if field_results:
                field_accuracy[field.value] = sum(field_results) / len(field_results)
            else:
                field_accuracy[field.value] = 0.0
        
        # Get top errors
        all_errors = []
        for provider in providers:
            for result in provider.validation_results.values():
                all_errors.extend(result.errors)
        
        # Count error frequency
        error_counts = {}
        for error in all_errors:
            error_counts[error] = error_counts.get(error, 0) + 1
        
        top_errors = sorted(error_counts.items(), key=lambda x: x[1], reverse=True)[:10]
        
        # Generate recommendations
        recommendations = []
        if flagged_count > total_providers * 0.1:
            recommendations.append("High number of flagged providers. Consider reviewing validation rules.")
        
        if sum(confidence_scores) / len(confidence_scores) < 0.7:
            recommendations.append("Low average confidence. Consider improving data sources.")
        
        # Create report
        report = ValidationReport(
            report_id=str(uuid4()),
            total_providers=total_providers,
            validation_summary={
                ValidationStatus.VALIDATED.value: validated_count,
                ValidationStatus.FLAGGED.value: flagged_count,
                ValidationStatus.PENDING.value: total_providers - validated_count - flagged_count
            },
            confidence_distribution=confidence_distribution,
            field_accuracy=field_accuracy,
            top_errors=[{"error": error, "count": count} for error, count in top_errors],
            recommendations=recommendations,
            processing_time_seconds=0.0,  # Would be calculated in real implementation
            agent_performance=[]  # Would be populated with actual agent metrics
        )
        
        return report
    
    async def _get_provider(self, provider_id: str) -> Optional[Provider]:
        """Get provider by ID."""
        try:
            return await self.db_manager.get_provider(provider_id)
        except Exception as e:
            self.logger.error(f"Error getting provider {provider_id}: {e}")
            return None
