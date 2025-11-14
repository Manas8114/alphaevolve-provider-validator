"""
Abstract base agent class for the healthcare provider validation system.
"""

import asyncio
import uuid
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict, List, Optional, Union
from dataclasses import dataclass

from ..core.models import Provider, ValidationResult, AgentMetrics, ValidationTask
from ..core.enums import AgentStatus, Priority
from ..core.exceptions import AgentError, ValidationError
from ..utils.logger import get_logger
from ..utils.retry_handler import RetryHandler


@dataclass
class AgentEvent:
    """Event emitted by agents for observability."""
    event_type: str
    agent_id: str
    timestamp: datetime
    data: Dict[str, Any]


class BaseAgent(ABC):
    """
    Abstract base class for all validation agents.
    
    Provides common functionality including:
    - Async execution support
    - Structured logging with context
    - Metrics collection
    - Event emission for observability
    - Graceful error handling
    - Resource cleanup
    """
    
    def __init__(self, agent_type: str, max_retries: int = 3, timeout: int = 300):
        self.agent_id = str(uuid.uuid4())
        self.agent_type = agent_type
        self.max_retries = max_retries
        self.timeout = timeout
        self.status = AgentStatus.IDLE
        self.logger = get_logger(f"{agent_type}_{self.agent_id[:8]}")
        self.retry_handler = RetryHandler(max_retries=max_retries)
        
        # Metrics tracking
        self.metrics = AgentMetrics(
            agent_id=self.agent_id,
            agent_type=agent_type,
            start_time=datetime.utcnow(),
            status=AgentStatus.IDLE,
            providers_processed=0,
            successful_validations=0,
            failed_validations=0,
            api_calls_made=0,
            errors_encountered=0
        )
        
        # Event handlers
        self._event_handlers: List[callable] = []
        
        self.logger.info(f"Initialized {agent_type} agent with ID: {self.agent_id}")
    
    @abstractmethod
    async def execute(self, task: ValidationTask) -> Dict[str, Any]:
        """
        Execute the agent's primary task.
        
        Args:
            task: Validation task to execute
            
        Returns:
            Dictionary containing execution results
            
        Raises:
            AgentError: If execution fails
        """
        pass
    
    @abstractmethod
    async def validate_provider(self, provider: Provider) -> List[ValidationResult]:
        """
        Validate a healthcare provider.
        
        Args:
            provider: Provider to validate
            
        Returns:
            List of validation results
            
        Raises:
            ValidationError: If validation fails
        """
        pass
    
    async def run(self, task: ValidationTask) -> Dict[str, Any]:
        """
        Run the agent with proper error handling and metrics tracking.
        
        Args:
            task: Task to execute
            
        Returns:
            Execution results
        """
        self.status = AgentStatus.RUNNING
        self.metrics.start_time = datetime.utcnow()
        self.metrics.status = AgentStatus.RUNNING
        
        self.logger.info(f"Starting execution of task {task.task_id}")
        self._emit_event("execution_started", {"task_id": task.task_id})
        
        try:
            # Execute with timeout
            result = await asyncio.wait_for(
                self.execute(task),
                timeout=self.timeout
            )
            
            self.metrics.successful_validations += 1
            self.metrics.status = AgentStatus.COMPLETED
            
            self.logger.info(f"Successfully completed task {task.task_id}")
            self._emit_event("execution_completed", {
                "task_id": task.task_id,
                "result": result
            })
            
            return result
            
        except asyncio.TimeoutError:
            self.metrics.errors_encountered += 1
            self.metrics.status = AgentStatus.FAILED
            error_msg = f"Task {task.task_id} timed out after {self.timeout} seconds"
            self.logger.error(error_msg)
            self._emit_event("execution_timeout", {"task_id": task.task_id})
            raise AgentError(error_msg)
            
        except Exception as e:
            self.metrics.errors_encountered += 1
            self.metrics.failed_validations += 1
            self.metrics.status = AgentStatus.FAILED
            
            error_msg = f"Task {task.task_id} failed: {str(e)}"
            self.logger.error(error_msg, exc_info=True)
            self._emit_event("execution_failed", {
                "task_id": task.task_id,
                "error": str(e)
            })
            
            raise AgentError(error_msg) from e
            
        finally:
            self.metrics.end_time = datetime.utcnow()
            self.metrics.execution_time_seconds = (
                self.metrics.end_time - self.metrics.start_time
            ).total_seconds()
            
            self.status = AgentStatus.IDLE
            self._emit_event("execution_finished", {
                "task_id": task.task_id,
                "metrics": self.metrics.dict()
            })
    
    async def retry_execution(self, task: ValidationTask) -> Dict[str, Any]:
        """
        Execute with retry logic.
        
        Args:
            task: Task to execute
            
        Returns:
            Execution results
        """
        async def _execute():
            return await self.execute(task)
        
        return await self.retry_handler.execute_with_retry(_execute)
    
    def add_event_handler(self, handler: callable):
        """Add an event handler for agent events."""
        self._event_handlers.append(handler)
    
    def remove_event_handler(self, handler: callable):
        """Remove an event handler."""
        if handler in self._event_handlers:
            self._event_handlers.remove(handler)
    
    def _emit_event(self, event_type: str, data: Dict[str, Any]):
        """Emit an event to all registered handlers."""
        event = AgentEvent(
            event_type=event_type,
            agent_id=self.agent_id,
            timestamp=datetime.utcnow(),
            data=data
        )
        
        for handler in self._event_handlers:
            try:
                handler(event)
            except Exception as e:
                self.logger.error(f"Error in event handler: {e}")
    
    def get_metrics(self) -> AgentMetrics:
        """Get current agent metrics."""
        return self.metrics
    
    def reset_metrics(self):
        """Reset agent metrics."""
        self.metrics = AgentMetrics(
            agent_id=self.agent_id,
            agent_type=self.agent_type,
            start_time=datetime.utcnow(),
            status=AgentStatus.IDLE,
            providers_processed=0,
            successful_validations=0,
            failed_validations=0,
            api_calls_made=0,
            errors_encountered=0
        )
    
    async def health_check(self) -> Dict[str, Any]:
        """
        Perform a health check on the agent.
        
        Returns:
            Health status information
        """
        return {
            "agent_id": self.agent_id,
            "agent_type": self.agent_type,
            "status": self.status.value,
            "uptime_seconds": (datetime.utcnow() - self.metrics.start_time).total_seconds(),
            "metrics": self.metrics.dict(),
            "healthy": self.status != AgentStatus.FAILED
        }
    
    async def cleanup(self):
        """Cleanup resources when agent is shut down."""
        self.logger.info(f"Cleaning up agent {self.agent_id}")
        self._emit_event("agent_cleanup", {"agent_id": self.agent_id})
    
    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(id={self.agent_id[:8]}, type={self.agent_type}, status={self.status.value})"
