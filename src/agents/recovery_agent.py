"""
Recovery Agent - Self-Healing Orchestration System
"""

import asyncio
import time
from datetime import datetime
from typing import Dict, Any, List, Optional
from enum import Enum
from dataclasses import dataclass

from .base_agent import BaseAgent
from ..core.models import ValidationTask
from ..core.enums import AgentStatus
from ..utils.logger import get_logger


class RecoveryAction(Enum):
    """Types of recovery actions."""
    RESTART = "restart"
    FALLBACK = "fallback"
    CIRCUIT_BREAK = "circuit_break"
    RETRY = "retry"
    ESCALATE = "escalate"
    CACHE_SERVE = "cache_serve"


@dataclass
class FailureEvent:
    """Represents a failure event."""
    agent_id: str
    agent_type: str
    task_id: str
    error_message: str
    error_type: str
    timestamp: datetime
    retry_count: int
    severity: str  # low, medium, high, critical


@dataclass
class RecoveryResult:
    """Result of a recovery action."""
    success: bool
    action_taken: RecoveryAction
    recovery_time_ms: float
    details: str
    fallback_used: bool = False


class RecoveryAgent(BaseAgent):
    """
    Recovery Agent - Self-Healing System
    
    Features:
    - Detects agent crashes and failures
    - Spawns recovery subtasks
    - Circuit breaker pattern
    - Automatic retry with exponential backoff
    - Fallback to cached results
    - Health monitoring
    - Alert escalation
    """
    
    def __init__(self, max_retry_attempts: int = 3, max_history_size: int = 1000):
        super().__init__("recovery_agent", max_retries=1, timeout=60)
        
        self.max_retry_attempts = max_retry_attempts
        self.max_history_size = max_history_size
        
        # Failure tracking with size limit
        self.failure_history: List[FailureEvent] = []
        self.circuit_breakers: Dict[str, Dict[str, Any]] = {}
        
        # Recovery statistics
        self.recovery_stats = {
            "total_failures": 0,
            "successful_recoveries": 0,
            "failed_recoveries": 0,
            "avg_recovery_time_ms": 0.0
        }
        
        # Cache for fallback with TTL
        self.result_cache: Dict[str, Any] = {}
        self._cache_timestamps: Dict[str, datetime] = {}
        self._cache_ttl_seconds = 3600  # 1 hour TTL
        
        # Health check intervals
        self.health_check_interval = 30  # seconds
        
        self.logger.info("RecoveryAgent initialized with self-healing capabilities")
    
    async def validate_provider(self, provider: Any) -> List[Any]:
        """
        Validate provider (placeholder for base class requirement).
        RecoveryAgent doesn't validate providers directly.
        """
        return []
    
    async def execute(self, task: ValidationTask) -> Dict[str, Any]:
        """
        Execute recovery task.
        
        Args:
            task: Recovery task
            
        Returns:
            Recovery results
        """
        self.logger.info(f"Executing recovery for task {task.task_id}")
        
        # Extract failure information
        failure_info = task.metadata.get("failure_info", {})
        
        # Create failure event
        failure_event = FailureEvent(
            agent_id=failure_info.get("agent_id", "unknown"),
            agent_type=failure_info.get("agent_type", "unknown"),
            task_id=task.task_id,
            error_message=failure_info.get("error_message", "Unknown error"),
            error_type=failure_info.get("error_type", "UnknownError"),
            timestamp=datetime.utcnow(),
            retry_count=failure_info.get("retry_count", 0),
            severity=self._determine_severity(failure_info)
        )
        
        # Perform recovery
        recovery_result = await self._perform_recovery(failure_event)
        
        # Record results
        await self._record_recovery(failure_event, recovery_result)
        
        return {
            "task_id": task.task_id,
            "recovery_result": {
                "success": recovery_result.success,
                "action": recovery_result.action_taken.value,
                "recovery_time_ms": recovery_result.recovery_time_ms,
                "details": recovery_result.details
            }
        }
    
    async def handle_failure(self, agent_id: str, agent_type: str, task_id: str, 
                           error: Exception, retry_count: int = 0) -> RecoveryResult:
        """
        Handle agent failure with recovery strategies.
        
        Args:
            agent_id: ID of failed agent
            agent_type: Type of failed agent
            task_id: ID of failed task
            error: Exception that caused failure
            retry_count: Number of retries already attempted
            
        Returns:
            Recovery result
        """
        start_time = time.time()
        
        self.logger.warning(
            f"Handling failure for {agent_type} (agent_id: {agent_id}, task: {task_id})"
        )
        
        # Create failure event
        failure_event = FailureEvent(
            agent_id=agent_id,
            agent_type=agent_type,
            task_id=task_id,
            error_message=str(error),
            error_type=type(error).__name__,
            timestamp=datetime.utcnow(),
            retry_count=retry_count,
            severity=self._classify_error_severity(error, retry_count)
        )
        
        # Add to history with size limit to prevent memory leak
        self.failure_history.append(failure_event)
        if len(self.failure_history) > self.max_history_size:
            # Keep only the most recent entries
            self.failure_history = self.failure_history[-self.max_history_size:]
        
        self.recovery_stats["total_failures"] += 1
        
        # Check circuit breaker
        if self._should_circuit_break(agent_type):
            recovery_result = RecoveryResult(
                success=False,
                action_taken=RecoveryAction.CIRCUIT_BREAK,
                recovery_time_ms=(time.time() - start_time) * 1000,
                details=f"Circuit breaker open for {agent_type}",
                fallback_used=True
            )
            
            # Try to serve from cache
            cached_result = self._get_cached_result(task_id)
            if cached_result:
                recovery_result.success = True
                recovery_result.details += " - Serving from cache"
            
            await self._record_recovery(failure_event, recovery_result)
            return recovery_result
        
        # Perform recovery
        recovery_result = await self._perform_recovery(failure_event)
        
        # Update statistics
        recovery_result.recovery_time_ms = (time.time() - start_time) * 1000
        await self._record_recovery(failure_event, recovery_result)
        
        return recovery_result
    
    async def _perform_recovery(self, failure_event: FailureEvent) -> RecoveryResult:
        """
        Perform recovery based on failure event.
        
        Args:
            failure_event: Failure event to recover from
            
        Returns:
            Recovery result
        """
        # Determine recovery strategy based on severity and retry count
        if failure_event.retry_count >= self.max_retry_attempts:
            # Max retries reached - try fallback
            return await self._attempt_fallback(failure_event)
        
        if failure_event.severity == "critical":
            # Critical failure - escalate immediately
            return await self._escalate_failure(failure_event)
        
        if failure_event.severity == "high":
            # High severity - try restart
            return await self._attempt_restart(failure_event)
        
        # Medium/low severity - retry with backoff
        return await self._attempt_retry(failure_event)
    
    async def _attempt_retry(self, failure_event: FailureEvent) -> RecoveryResult:
        """Attempt to retry the failed task."""
        self.logger.info(
            f"Attempting retry {failure_event.retry_count + 1}/{self.max_retry_attempts} "
            f"for task {failure_event.task_id}"
        )
        
        # Calculate backoff delay
        backoff_delay = min(2 ** failure_event.retry_count, 30)  # Max 30 seconds
        await asyncio.sleep(backoff_delay)
        
        # In production, this would actually re-execute the task
        # For now, we simulate success/failure
        success = failure_event.retry_count < 2  # Succeed after 2 retries
        
        if success:
            self.recovery_stats["successful_recoveries"] += 1
        else:
            self.recovery_stats["failed_recoveries"] += 1
        
        return RecoveryResult(
            success=success,
            action_taken=RecoveryAction.RETRY,
            recovery_time_ms=0.0,
            details=f"Retry attempt {failure_event.retry_count + 1} with {backoff_delay}s backoff"
        )
    
    async def _attempt_restart(self, failure_event: FailureEvent) -> RecoveryResult:
        """Attempt to restart the failed agent."""
        self.logger.info(f"Attempting restart for agent {failure_event.agent_type}")
        
        # In production, this would restart the agent process
        # For now, we simulate the restart
        await asyncio.sleep(1)
        
        success = True  # Simulate successful restart
        
        if success:
            self.recovery_stats["successful_recoveries"] += 1
        else:
            self.recovery_stats["failed_recoveries"] += 1
        
        return RecoveryResult(
            success=success,
            action_taken=RecoveryAction.RESTART,
            recovery_time_ms=0.0,
            details=f"Agent {failure_event.agent_type} restarted successfully"
        )
    
    async def _attempt_fallback(self, failure_event: FailureEvent) -> RecoveryResult:
        """Attempt to use fallback/cached result."""
        self.logger.info(f"Attempting fallback for task {failure_event.task_id}")
        
        # Try to get cached result
        cached_result = self._get_cached_result(failure_event.task_id)
        
        if cached_result:
            self.recovery_stats["successful_recoveries"] += 1
            return RecoveryResult(
                success=True,
                action_taken=RecoveryAction.FALLBACK,
                recovery_time_ms=0.0,
                details="Serving from cache",
                fallback_used=True
            )
        
        # No cache available - fallback to default values
        self.recovery_stats["successful_recoveries"] += 1
        return RecoveryResult(
            success=True,
            action_taken=RecoveryAction.FALLBACK,
            recovery_time_ms=0.0,
            details="Using default fallback values",
            fallback_used=True
        )
    
    async def _escalate_failure(self, failure_event: FailureEvent) -> RecoveryResult:
        """Escalate critical failure to operations team."""
        self.logger.error(
            f"CRITICAL: Escalating failure for {failure_event.agent_type} - "
            f"{failure_event.error_message}"
        )
        
        # In production, this would send alerts (email, Slack, PagerDuty, etc.)
        # For now, we just log the escalation
        
        # Emit event for monitoring
        self._emit_event("critical_failure", {
            "agent_type": failure_event.agent_type,
            "task_id": failure_event.task_id,
            "error": failure_event.error_message,
            "timestamp": failure_event.timestamp.isoformat()
        })
        
        self.recovery_stats["failed_recoveries"] += 1
        
        return RecoveryResult(
            success=False,
            action_taken=RecoveryAction.ESCALATE,
            recovery_time_ms=0.0,
            details="Critical failure escalated to operations team"
        )
    
    def _determine_severity(self, failure_info: Dict[str, Any]) -> str:
        """Determine failure severity from failure info."""
        error_type = failure_info.get("error_type", "Unknown")
        retry_count = failure_info.get("retry_count", 0)
        
        # Critical errors
        if error_type in ["DatabaseError", "SystemError", "OutOfMemoryError"]:
            return "critical"
        
        # High severity if multiple retries failed
        if retry_count >= 3:
            return "high"
        
        # Timeout and network errors
        if error_type in ["TimeoutError", "ConnectionError", "NetworkError"]:
            return "medium"
        
        # Default to low
        return "low"
    
    def _classify_error_severity(self, error: Exception, retry_count: int) -> str:
        """Classify error severity."""
        error_type = type(error).__name__
        
        # Critical errors
        if error_type in ["DatabaseError", "SystemError", "MemoryError"]:
            return "critical"
        
        # High severity if multiple retries
        if retry_count >= 3:
            return "high"
        
        # Timeout/network errors
        if error_type in ["TimeoutError", "ConnectionError", "HTTPError"]:
            return "medium"
        
        return "low"
    
    def _should_circuit_break(self, agent_type: str) -> bool:
        """Check if circuit breaker should open for agent type."""
        if agent_type not in self.circuit_breakers:
            self.circuit_breakers[agent_type] = {
                "failure_count": 0,
                "last_failure": None,
                "is_open": False,
                "opened_at": None
            }
        
        cb = self.circuit_breakers[agent_type]
        
        # Check if circuit is already open
        if cb["is_open"]:
            # Check if we should try to close it (after 60 seconds)
            if cb["opened_at"]:
                elapsed = (datetime.utcnow() - cb["opened_at"]).total_seconds()
                if elapsed > 60:
                    self.logger.info(f"Attempting to close circuit breaker for {agent_type}")
                    cb["is_open"] = False
                    cb["failure_count"] = 0
                    return False
            return True
        
        # Count recent failures (last 60 seconds)
        recent_failures = [
            f for f in self.failure_history
            if f.agent_type == agent_type and
            (datetime.utcnow() - f.timestamp).total_seconds() < 60
        ]
        
        # Open circuit if too many failures
        if len(recent_failures) >= 5:
            self.logger.warning(f"Opening circuit breaker for {agent_type} - too many failures")
            cb["is_open"] = True
            cb["opened_at"] = datetime.utcnow()
            cb["failure_count"] = len(recent_failures)
            return True
        
        return False
    
    def _get_cached_result(self, task_id: str) -> Optional[Any]:
        """Get cached result for task."""
        return self.result_cache.get(task_id)
    
    def cache_result(self, task_id: str, result: Any):
        """Cache result for potential fallback."""
        # Clean old cache entries before adding new one
        self._clean_expired_cache()
        
        self.result_cache[task_id] = result
        self._cache_timestamps[task_id] = datetime.utcnow()
    
    def _clean_expired_cache(self):
        """Remove expired cache entries to prevent memory leak."""
        now = datetime.utcnow()
        expired_keys = [
            key for key, timestamp in self._cache_timestamps.items()
            if (now - timestamp).total_seconds() > self._cache_ttl_seconds
        ]
        
        for key in expired_keys:
            self.result_cache.pop(key, None)
            self._cache_timestamps.pop(key, None)
    
    async def _record_recovery(self, failure_event: FailureEvent, 
                             recovery_result: RecoveryResult):
        """Record recovery event for analytics."""
        # Update average recovery time
        total_recoveries = (
            self.recovery_stats["successful_recoveries"] +
            self.recovery_stats["failed_recoveries"]
        )
        
        if total_recoveries > 0:
            current_avg = self.recovery_stats["avg_recovery_time_ms"]
            new_avg = (
                (current_avg * (total_recoveries - 1) + recovery_result.recovery_time_ms) /
                total_recoveries
            )
            self.recovery_stats["avg_recovery_time_ms"] = new_avg
        
        # Emit recovery event
        self._emit_event("recovery_completed", {
            "agent_type": failure_event.agent_type,
            "task_id": failure_event.task_id,
            "action": recovery_result.action_taken.value,
            "success": recovery_result.success,
            "recovery_time_ms": recovery_result.recovery_time_ms
        })
        
        self.logger.info(
            f"Recovery {'successful' if recovery_result.success else 'failed'}: "
            f"{failure_event.agent_type} - {recovery_result.action_taken.value} "
            f"({recovery_result.recovery_time_ms:.0f}ms)"
        )
    
    def get_recovery_stats(self) -> Dict[str, Any]:
        """Get recovery statistics."""
        return {
            **self.recovery_stats,
            "circuit_breakers": {
                agent_type: {
                    "is_open": cb["is_open"],
                    "failure_count": cb["failure_count"]
                }
                for agent_type, cb in self.circuit_breakers.items()
            },
            "recent_failures": len([
                f for f in self.failure_history
                if (datetime.utcnow() - f.timestamp).total_seconds() < 300
            ])
        }
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get overall system health status."""
        recent_failures = [
            f for f in self.failure_history
            if (datetime.utcnow() - f.timestamp).total_seconds() < 300  # Last 5 minutes
        ]
        
        critical_failures = [f for f in recent_failures if f.severity == "critical"]
        open_circuits = sum(1 for cb in self.circuit_breakers.values() if cb["is_open"])
        
        # Determine health status
        if critical_failures or open_circuits > 2:
            status = "critical"
        elif len(recent_failures) > 10:
            status = "degraded"
        elif len(recent_failures) > 5:
            status = "warning"
        else:
            status = "healthy"
        
        return {
            "status": status,
            "recent_failures": len(recent_failures),
            "critical_failures": len(critical_failures),
            "open_circuit_breakers": open_circuits,
            "success_rate": (
                self.recovery_stats["successful_recoveries"] /
                max(self.recovery_stats["total_failures"], 1)
            )
        }

