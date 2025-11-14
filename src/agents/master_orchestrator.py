"""
Master Orchestrator Agent for coordinating the validation workflow.
"""

import asyncio
import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional, Set
from dataclasses import dataclass
from enum import Enum

from .base_agent import BaseAgent
from ..core.models import Provider, ValidationTask, AgentMetrics, SystemMetrics
from ..core.enums import AgentStatus, Priority, ValidationStatus
from ..core.exceptions import AgentError
from ..utils.logger import get_logger
from ..utils.rate_limiter import rate_limiter


class WorkflowState(Enum):
    """Workflow execution states."""
    INITIALIZING = "initializing"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass
class WorkflowNode:
    """Node in the workflow DAG."""
    task_id: str
    agent_type: str
    dependencies: Set[str]
    priority: Priority
    status: AgentStatus
    created_at: datetime
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    retry_count: int = 0
    max_retries: int = 3


class MasterOrchestrator(BaseAgent):
    """
    Master orchestrator for coordinating multi-agent validation workflow.
    
    Features:
    - DAG-based task scheduling
    - Priority queue management
    - Parallel execution with asyncio
    - Progress tracking
    - Checkpoint/resume capability
    - Dynamic agent allocation
    """
    
    def __init__(self, max_concurrent_tasks: int = 10):
        super().__init__("master_orchestrator", max_retries=1, timeout=3600)
        
        self.max_concurrent_tasks = max_concurrent_tasks
        self.workflow_state = WorkflowState.INITIALIZING
        self.workflow_nodes: Dict[str, WorkflowNode] = {}
        self.task_queue: asyncio.PriorityQueue = asyncio.PriorityQueue()
        self.running_tasks: Dict[str, asyncio.Task] = {}
        self.completed_tasks: Set[str] = set()
        self.failed_tasks: Set[str] = set()
        
        # Agent registry
        self.agents: Dict[str, BaseAgent] = {}
        self.agent_availability: Dict[str, bool] = {}
        
        # Metrics
        self.system_metrics = SystemMetrics()
        self.workflow_start_time: Optional[datetime] = None
        
        # Background tasks tracking for proper cleanup
        self._background_tasks: Set[asyncio.Task] = set()
        self._cleanup_done = False
        
        self.logger.info("Master Orchestrator initialized")
    
    async def execute(self, task: ValidationTask) -> Dict[str, Any]:
        """
        Execute a validation task through the orchestrator.
        
        Args:
            task: Validation task to execute
            
        Returns:
            Execution results
        """
        self.logger.info(f"Executing task {task.task_id}")
        
        # Create workflow node
        node = WorkflowNode(
            task_id=task.task_id,
            agent_type=task.agent_type,
            dependencies=set(),
            priority=task.priority,
            status=AgentStatus.IDLE,
            created_at=datetime.utcnow()
        )
        
        self.workflow_nodes[task.task_id] = node
        
        # Add to task queue
        await self.task_queue.put((task.priority.value, task.task_id, task))
        
        # Start workflow execution if not already running
        if self.workflow_state == WorkflowState.INITIALIZING:
            await self._start_workflow()
        
        return {"task_id": task.task_id, "status": "queued"}
    
    async def validate_provider(self, provider: Provider) -> List[Dict[str, Any]]:
        """
        Validate a provider through the complete workflow.
        
        Args:
            provider: Provider to validate
            
        Returns:
            List of validation results
        """
        self.logger.info(f"Starting validation for provider {provider.id}")
        
        # Create validation tasks for each field
        tasks = []
        for field in provider.validation_results.keys():
            task = ValidationTask(
                task_id=str(uuid.uuid4()),
                provider_id=provider.id,
                agent_type="data_validator",
                priority=Priority.HIGH,
                fields_to_validate=[field]
            )
            tasks.append(task)
        
        # Execute all tasks
        results = []
        for task in tasks:
            try:
                result = await self.execute(task)
                results.append(result)
            except Exception as e:
                self.logger.error(f"Task {task.task_id} failed: {e}")
                results.append({"task_id": task.task_id, "status": "failed", "error": str(e)})
        
        return results
    
    async def _start_workflow(self):
        """Start the workflow execution."""
        self.workflow_state = WorkflowState.RUNNING
        self.workflow_start_time = datetime.utcnow()
        
        self.logger.info("Starting workflow execution")
        
        # Start task processor and track it
        task1 = asyncio.create_task(self._process_task_queue())
        self._background_tasks.add(task1)
        task1.add_done_callback(self._background_tasks.discard)
        
        # Start metrics collector and track it
        task2 = asyncio.create_task(self._collect_metrics())
        self._background_tasks.add(task2)
        task2.add_done_callback(self._background_tasks.discard)
    
    async def _process_task_queue(self):
        """Process tasks from the queue."""
        while self.workflow_state == WorkflowState.RUNNING:
            try:
                # Get next task from queue
                priority, task_id, task = await asyncio.wait_for(
                    self.task_queue.get(),
                    timeout=1.0
                )
                
                # Check if we can start the task
                if len(self.running_tasks) >= self.max_concurrent_tasks:
                    # Put task back in queue
                    await self.task_queue.put((priority, task_id, task))
                    await asyncio.sleep(0.1)
                    continue
                
                # Start task execution
                await self._execute_task(task)
                
            except asyncio.TimeoutError:
                # No tasks in queue, continue
                continue
            except Exception as e:
                self.logger.error(f"Error processing task queue: {e}")
    
    async def _execute_task(self, task: ValidationTask):
        """Execute a single task."""
        node = self.workflow_nodes.get(task.task_id)
        if not node:
            self.logger.error(f"Workflow node not found for task {task.task_id}")
            return
        
        # Check dependencies
        if not await self._check_dependencies(node):
            # Put task back in queue
            await self.task_queue.put((task.priority.value, task.task_id, task))
            return
        
        # Get available agent
        agent = await self._get_available_agent(task.agent_type)
        if not agent:
            # Put task back in queue
            await self.task_queue.put((task.priority.value, task.task_id, task))
            return
        
        # Start task execution
        node.status = AgentStatus.RUNNING
        node.started_at = datetime.utcnow()
        
        async def _run_task():
            try:
                result = await agent.run(task)
                node.status = AgentStatus.COMPLETED
                node.completed_at = datetime.utcnow()
                self.completed_tasks.add(task.task_id)
                
                self.logger.info(f"Task {task.task_id} completed successfully")
                return result
                
            except Exception as e:
                node.status = AgentStatus.FAILED
                node.retry_count += 1
                
                if node.retry_count < node.max_retries:
                    self.logger.warning(f"Task {task.task_id} failed, retrying ({node.retry_count}/{node.max_retries})")
                    # Put task back in queue for retry
                    await self.task_queue.put((task.priority.value, task.task_id, task))
                else:
                    self.logger.error(f"Task {task.task_id} failed after {node.max_retries} retries")
                    self.failed_tasks.add(task.task_id)
                
                raise e
            finally:
                # Remove from running tasks
                if task.task_id in self.running_tasks:
                    del self.running_tasks[task.task_id]
                
                # Release agent
                await self._release_agent(agent)
        
        # Add to running tasks
        self.running_tasks[task.task_id] = asyncio.create_task(_run_task())
    
    async def _check_dependencies(self, node: WorkflowNode) -> bool:
        """Check if all dependencies are satisfied."""
        for dep_id in node.dependencies:
            if dep_id not in self.completed_tasks:
                return False
        return True
    
    async def _get_available_agent(self, agent_type: str) -> Optional[BaseAgent]:
        """Get an available agent of the specified type."""
        # This is a simplified implementation
        # In production, you'd have a more sophisticated agent pool
        
        if agent_type not in self.agents:
            # Create agent instance (this would be done by a factory)
            self.logger.warning(f"Agent type {agent_type} not registered")
            return None
        
        agent = self.agents[agent_type]
        
        if not self.agent_availability.get(agent.agent_id, True):
            return None
        
        # Mark agent as busy
        self.agent_availability[agent.agent_id] = False
        return agent
    
    async def _release_agent(self, agent: BaseAgent):
        """Release an agent back to the pool."""
        self.agent_availability[agent.agent_id] = True
    
    async def _collect_metrics(self):
        """Collect system metrics periodically."""
        while self.workflow_state == WorkflowState.RUNNING:
            try:
                # Update system metrics
                self.system_metrics.total_providers = len(self.workflow_nodes)
                self.system_metrics.validated_providers = len(self.completed_tasks)
                self.system_metrics.flagged_providers = len(self.failed_tasks)
                
                if self.workflow_start_time:
                    elapsed = (datetime.utcnow() - self.workflow_start_time).total_seconds()
                    self.system_metrics.uptime_seconds = elapsed
                    
                    if elapsed > 0:
                        self.system_metrics.processing_speed = len(self.completed_tasks) / (elapsed / 60)
                
                # Emit metrics event
                self._emit_event("metrics_updated", {
                    "system_metrics": self.system_metrics.dict()
                })
                
                await asyncio.sleep(10)  # Update every 10 seconds
                
            except Exception as e:
                self.logger.error(f"Error collecting metrics: {e}")
                await asyncio.sleep(10)
    
    def register_agent(self, agent: BaseAgent):
        """Register an agent with the orchestrator."""
        self.agents[agent.agent_type] = agent
        self.agent_availability[agent.agent_id] = True
        self.logger.info(f"Registered agent {agent.agent_type} with ID {agent.agent_id}")
    
    def get_workflow_status(self) -> Dict[str, Any]:
        """Get current workflow status."""
        return {
            "state": self.workflow_state.value,
            "total_tasks": len(self.workflow_nodes),
            "running_tasks": len(self.running_tasks),
            "completed_tasks": len(self.completed_tasks),
            "failed_tasks": len(self.failed_tasks),
            "queue_size": self.task_queue.qsize(),
            "system_metrics": self.system_metrics.dict()
        }
    
    async def pause_workflow(self):
        """Pause the workflow execution."""
        self.workflow_state = WorkflowState.PAUSED
        self.logger.info("Workflow paused")
    
    async def resume_workflow(self):
        """Resume the workflow execution."""
        self.workflow_state = WorkflowState.RUNNING
        self.logger.info("Workflow resumed")
    
    async def stop_workflow(self):
        """Stop the workflow execution."""
        self.workflow_state = WorkflowState.COMPLETED
        
        # Cancel all running tasks
        for task in self.running_tasks.values():
            if not task.done():
                task.cancel()
        
        # Cancel all background tasks
        for task in self._background_tasks:
            if not task.done():
                task.cancel()
        
        # Wait for all tasks to finish cancellation
        if self.running_tasks:
            await asyncio.gather(*self.running_tasks.values(), return_exceptions=True)
        
        if self._background_tasks:
            await asyncio.gather(*self._background_tasks, return_exceptions=True)
        
        self.logger.info("Workflow stopped")
    
    async def cleanup(self):
        """Cleanup orchestrator resources."""
        if not self._cleanup_done:
            self._cleanup_done = True
            
            # Stop workflow if running
            if self.workflow_state == WorkflowState.RUNNING:
                await self.stop_workflow()
            
            # Clear task queues
            while not self.task_queue.empty():
                try:
                    self.task_queue.get_nowait()
                except asyncio.QueueEmpty:
                    break
            
            self.logger.info("Master Orchestrator cleaned up")
        
        await super().cleanup()
    
    def get_workflow_visualization_data(self) -> Dict[str, Any]:
        """Get data for workflow visualization."""
        nodes = []
        edges = []
        
        for task_id, node in self.workflow_nodes.items():
            nodes.append({
                "id": task_id,
                "label": f"{node.agent_type}",
                "status": node.status.value,
                "priority": node.priority.value
            })
            
            for dep_id in node.dependencies:
                edges.append({
                    "from": dep_id,
                    "to": task_id
                })
        
        return {
            "nodes": nodes,
            "edges": edges,
            "state": self.workflow_state.value
        }
