"""
Unit tests for agent classes.
"""

import pytest
import asyncio
from unittest.mock import Mock, AsyncMock, patch
from datetime import datetime

from src.agents.base_agent import BaseAgent
from src.agents.master_orchestrator import MasterOrchestrator
from src.agents.data_validator import DataValidator
from src.agents.enrichment_agent import EnrichmentAgent
from src.agents.qa_agent import QAAgent
from src.agents.directory_manager import DirectoryManager
from src.core.models import Provider, ValidationTask, ValidationResult
from src.core.enums import AgentStatus, Priority, ValidationField, ValidationStatus


class TestBaseAgent:
    """Test the base agent class."""
    
    @pytest.mark.asyncio
    async def test_agent_initialization(self):
        """Test agent initialization."""
        agent = BaseAgent("test_agent", max_retries=3, timeout=300)
        
        assert agent.agent_type == "test_agent"
        assert agent.max_retries == 3
        assert agent.timeout == 300
        assert agent.status == AgentStatus.IDLE
        assert agent.agent_id is not None
    
    @pytest.mark.asyncio
    async def test_agent_metrics_tracking(self):
        """Test agent metrics tracking."""
        agent = BaseAgent("test_agent")
        
        # Initial metrics
        metrics = agent.get_metrics()
        assert metrics.agent_type == "test_agent"
        assert metrics.status == AgentStatus.IDLE
        assert metrics.providers_processed == 0
        
        # Update metrics
        agent.metrics.providers_processed = 5
        agent.metrics.successful_validations = 4
        agent.metrics.failed_validations = 1
        
        updated_metrics = agent.get_metrics()
        assert updated_metrics.providers_processed == 5
        assert updated_metrics.successful_validations == 4
        assert updated_metrics.failed_validations == 1
        assert updated_metrics.success_rate == 80.0
    
    @pytest.mark.asyncio
    async def test_agent_health_check(self):
        """Test agent health check."""
        agent = BaseAgent("test_agent")
        
        health = await agent.health_check()
        
        assert health["agent_id"] == agent.agent_id
        assert health["agent_type"] == "test_agent"
        assert health["status"] == AgentStatus.IDLE.value
        assert health["healthy"] is True
    
    @pytest.mark.asyncio
    async def test_agent_cleanup(self):
        """Test agent cleanup."""
        agent = BaseAgent("test_agent")
        
        # Should not raise any exceptions
        await agent.cleanup()


class TestMasterOrchestrator:
    """Test the master orchestrator."""
    
    @pytest.mark.asyncio
    async def test_orchestrator_initialization(self):
        """Test orchestrator initialization."""
        orchestrator = MasterOrchestrator(max_concurrent_tasks=5)
        
        assert orchestrator.max_concurrent_tasks == 5
        assert orchestrator.workflow_state.value == "initializing"
        assert len(orchestrator.workflow_nodes) == 0
        assert len(orchestrator.running_tasks) == 0
    
    @pytest.mark.asyncio
    async def test_task_execution(self, sample_provider):
        """Test task execution."""
        orchestrator = MasterOrchestrator()
        
        # Create a validation task
        task = ValidationTask(
            task_id="test_task_1",
            provider_id=sample_provider.id,
            agent_type="data_validator",
            priority=Priority.HIGH,
            fields_to_validate=[ValidationField.NAME, ValidationField.NPI]
        )
        
        # Mock the execute method
        with patch.object(orchestrator, '_execute_task') as mock_execute:
            mock_execute.return_value = {"status": "completed"}
            
            result = await orchestrator.execute(task)
            
            assert result["task_id"] == "test_task_1"
            assert result["status"] == "queued"
    
    @pytest.mark.asyncio
    async def test_workflow_status(self):
        """Test workflow status reporting."""
        orchestrator = MasterOrchestrator()
        
        status = orchestrator.get_workflow_status()
        
        assert "state" in status
        assert "total_tasks" in status
        assert "running_tasks" in status
        assert "completed_tasks" in status
        assert "failed_tasks" in status
        assert "queue_size" in status
        assert "system_metrics" in status
    
    @pytest.mark.asyncio
    async def test_workflow_visualization_data(self):
        """Test workflow visualization data generation."""
        orchestrator = MasterOrchestrator()
        
        # Add some mock nodes
        orchestrator.workflow_nodes["task1"] = Mock()
        orchestrator.workflow_nodes["task1"].agent_type = "data_validator"
        orchestrator.workflow_nodes["task1"].status = AgentStatus.RUNNING
        orchestrator.workflow_nodes["task1"].priority = Priority.HIGH
        orchestrator.workflow_nodes["task1"].dependencies = set()
        
        viz_data = orchestrator.get_workflow_visualization_data()
        
        assert "nodes" in viz_data
        assert "edges" in viz_data
        assert "state" in viz_data
        assert len(viz_data["nodes"]) == 1


class TestDataValidator:
    """Test the data validator agent."""
    
    @pytest.mark.asyncio
    async def test_validator_initialization(self):
        """Test validator initialization."""
        validator = DataValidator()
        
        assert validator.agent_type == "data_validator"
        assert validator.validators is not None
        assert validator.domain_limits == {}
    
    @pytest.mark.asyncio
    async def test_phone_validation(self):
        """Test phone number validation."""
        validator = DataValidator()
        
        # Test valid phone numbers
        valid_phones = [
            "(555) 123-4567",
            "555-123-4567",
            "5551234567",
            "+1 555 123 4567"
        ]
        
        for phone in valid_phones:
            is_valid, error_msg, normalized = validator.validators.validate_phone(phone)
            assert is_valid, f"Phone {phone} should be valid: {error_msg}"
            assert normalized is not None
    
    @pytest.mark.asyncio
    async def test_email_validation(self):
        """Test email validation."""
        validator = DataValidator()
        
        # Test valid emails
        valid_emails = [
            "test@example.com",
            "user.name@domain.co.uk",
            "test+tag@example.org"
        ]
        
        for email in valid_emails:
            is_valid, error_msg = validator.validators.validate_email(email)
            assert is_valid, f"Email {email} should be valid: {error_msg}"
        
        # Test invalid emails
        invalid_emails = [
            "invalid-email",
            "@example.com",
            "test@",
            "test..test@example.com"
        ]
        
        for email in invalid_emails:
            is_valid, error_msg = validator.validators.validate_email(email)
            assert not is_valid, f"Email {email} should be invalid"
    
    @pytest.mark.asyncio
    async def test_npi_validation(self):
        """Test NPI validation."""
        validator = DataValidator()
        
        # Test valid NPI
        valid_npi = "1234567890"
        is_valid, error_msg = validator.validators.validate_npi(valid_npi)
        assert is_valid, f"NPI {valid_npi} should be valid: {error_msg}"
        
        # Test invalid NPI
        invalid_npis = [
            "123456789",  # Too short
            "12345678901",  # Too long
            "123456789a",  # Contains letter
            ""  # Empty
        ]
        
        for npi in invalid_npis:
            is_valid, error_msg = validator.validators.validate_npi(npi)
            assert not is_valid, f"NPI {npi} should be invalid"


class TestEnrichmentAgent:
    """Test the enrichment agent."""
    
    @pytest.mark.asyncio
    async def test_enrichment_initialization(self):
        """Test enrichment agent initialization."""
        agent = EnrichmentAgent()
        
        assert agent.agent_type == "enrichment_agent"
        assert agent.specialty_taxonomy is not None
        assert len(agent.specialty_taxonomy) > 0
    
    @pytest.mark.asyncio
    async def test_specialty_mapping(self):
        """Test specialty taxonomy mapping."""
        agent = EnrichmentAgent()
        
        # Test known specialty codes
        assert agent.specialty_taxonomy["207Q00000X"] == "Family Medicine"
        assert agent.specialty_taxonomy["207R00000X"] == "Internal Medicine"
        assert agent.specialty_taxonomy["207N00000X"] == "Dermatology"
    
    @pytest.mark.asyncio
    async def test_npi_data_processing(self, mock_api_responses):
        """Test NPI data processing."""
        agent = EnrichmentAgent()
        
        raw_data = mock_api_responses["npi_registry"]["data"]
        processed_data = await agent._process_npi_data(raw_data)
        
        assert "basic" in processed_data
        assert "taxonomy_codes" in processed_data
        assert "addresses" in processed_data
        assert "licenses" in processed_data


class TestQAAgent:
    """Test the QA agent."""
    
    @pytest.mark.asyncio
    async def test_qa_initialization(self):
        """Test QA agent initialization."""
        agent = QAAgent()
        
        assert agent.agent_type == "qa_agent"
        assert agent.confidence_engine is not None
        assert agent.fuzzy_matcher is not None
        assert agent.anomaly_detector is not None
        assert agent.consensus_builder is not None
        assert agent.reliability_tracker is not None
    
    @pytest.mark.asyncio
    async def test_confidence_calculation(self, sample_provider, sample_validation_result):
        """Test confidence score calculation."""
        agent = QAAgent()
        
        # Mock the confidence engine
        with patch.object(agent.confidence_engine, 'calculate_confidence') as mock_calc:
            mock_calc.return_value = 0.85
            
            confidence = await agent._calculate_enhanced_confidence(
                ValidationField.NAME, sample_validation_result, sample_provider
            )
            
            assert confidence == 0.85
            mock_calc.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_accuracy_determination(self, sample_validation_result, sample_provider):
        """Test accuracy determination logic."""
        agent = QAAgent()
        
        # Test high confidence + valid result
        sample_validation_result.confidence_score = 0.9
        sample_validation_result.is_valid = True
        assert agent._determine_accuracy(ValidationField.NAME, sample_validation_result, sample_provider)
        
        # Test low confidence
        sample_validation_result.confidence_score = 0.3
        assert not agent._determine_accuracy(ValidationField.NAME, sample_validation_result, sample_provider)
        
        # Test invalid result
        sample_validation_result.is_valid = False
        assert not agent._determine_accuracy(ValidationField.NAME, sample_validation_result, sample_provider)
    
    @pytest.mark.asyncio
    async def test_reliability_insights(self):
        """Test reliability insights generation."""
        agent = QAAgent()
        
        # Mock the reliability tracker
        with patch.object(agent.reliability_tracker, 'get_learning_progress') as mock_progress, \
             patch.object(agent.reliability_tracker, 'get_source_ranking') as mock_ranking, \
             patch.object(agent.reliability_tracker, 'get_source_insights') as mock_insights:
            
            mock_progress.return_value = {"total_sources": 5, "average_reliability": 0.8}
            mock_ranking.return_value = [{"source_name": "test", "reliability_score": 0.9}]
            mock_insights.return_value = {"insights": ["test insight"]}
            
            insights = await agent.get_reliability_insights()
            
            assert "learning_progress" in insights
            assert "source_ranking" in insights
            assert "top_sources" in insights


class TestDirectoryManager:
    """Test the directory manager agent."""
    
    @pytest.mark.asyncio
    async def test_directory_manager_initialization(self):
        """Test directory manager initialization."""
        manager = DirectoryManager()
        
        assert manager.agent_type == "directory_manager"
        assert manager.db_manager is not None
        assert len(manager.audit_logs) == 0
    
    @pytest.mark.asyncio
    async def test_provider_update(self, temp_db, sample_provider):
        """Test provider update functionality."""
        manager = DirectoryManager()
        manager.db_manager = temp_db
        
        # Create provider first
        provider_id = await manager.db_manager.create_provider(sample_provider)
        
        # Update provider
        updates = {
            "validation_status": ValidationStatus.VALIDATED.value,
            "overall_confidence": 0.9
        }
        
        success = await manager.db_manager.update_provider(provider_id, updates)
        assert success
        
        # Verify update
        updated_provider = await manager.db_manager.get_provider(provider_id)
        assert updated_provider.validation_status == ValidationStatus.VALIDATED
        assert updated_provider.overall_confidence == 0.9
    
    @pytest.mark.asyncio
    async def test_audit_log_generation(self, sample_provider):
        """Test audit log generation."""
        manager = DirectoryManager()
        
        # Mock the database manager
        with patch.object(manager.db_manager, 'save_audit_log') as mock_save:
            mock_save.return_value = "log_id_123"
            
            task = ValidationTask(
                task_id="test_task",
                provider_id=sample_provider.id,
                agent_type="directory_manager"
            )
            
            # Mock provider validation results
            sample_provider.validation_results = {
                ValidationField.NAME: ValidationResult(
                    field=ValidationField.NAME,
                    is_valid=True,
                    confidence_score=0.9,
                    confidence_level=ConfidenceLevel.HIGH,
                    original_value="Old Name",
                    validated_value="New Name"
                )
            }
            
            result = await manager._manage_provider_directory(sample_provider, task)
            
            assert result["provider_id"] == sample_provider.id
            assert result["status"] == "completed"
            assert "audit_logs" in result
            assert len(result["audit_logs"]) > 0
    
    @pytest.mark.asyncio
    async def test_validation_report_generation(self, sample_providers):
        """Test validation report generation."""
        manager = DirectoryManager()
        
        provider_ids = [f"provider_{i}" for i in range(len(sample_providers))]
        
        # Mock the database manager
        with patch.object(manager.db_manager, 'get_provider') as mock_get:
            mock_get.side_effect = sample_providers
            
            report = await manager.generate_validation_report(provider_ids)
            
            assert report.report_id is not None
            assert report.total_providers == len(provider_ids)
            assert "validation_summary" in report.dict()
            assert "confidence_distribution" in report.dict()
            assert "field_accuracy" in report.dict()


class TestAgentIntegration:
    """Test agent integration scenarios."""
    
    @pytest.mark.asyncio
    async def test_agent_workflow(self, sample_provider, mock_agents):
        """Test complete agent workflow."""
        # Mock the orchestrator
        orchestrator = mock_agents["master_orchestrator"]
        orchestrator.execute = AsyncMock(return_value={"status": "completed"})
        
        # Mock individual agents
        data_validator = mock_agents["data_validator"]
        data_validator.validate_provider = AsyncMock(return_value=[
            ValidationResult(
                field=ValidationField.NAME,
                is_valid=True,
                confidence_score=0.9,
                confidence_level=ConfidenceLevel.HIGH
            )
        ])
        
        enrichment_agent = mock_agents["enrichment_agent"]
        enrichment_agent.validate_provider = AsyncMock(return_value=[
            ValidationResult(
                field=ValidationField.SPECIALTY,
                is_valid=True,
                confidence_score=0.85,
                confidence_level=ConfidenceLevel.HIGH
            )
        ])
        
        qa_agent = mock_agents["qa_agent"]
        qa_agent.validate_provider = AsyncMock(return_value=[
            ValidationResult(
                field=ValidationField.NAME,
                is_valid=True,
                confidence_score=0.92,
                confidence_level=ConfidenceLevel.VERY_HIGH
            )
        ])
        
        directory_manager = mock_agents["directory_manager"]
        directory_manager.validate_provider = AsyncMock(return_value=[
            ValidationResult(
                field=ValidationField.DIRECTORY_UPDATE,
                is_valid=True,
                confidence_score=1.0,
                confidence_level=ConfidenceLevel.VERY_HIGH
            )
        ])
        
        # Test workflow execution
        orchestrator_result = await orchestrator.execute(
            ValidationTask(
                task_id="workflow_test",
                provider_id=sample_provider.id,
                agent_type="master_orchestrator"
            )
        )
        
        assert orchestrator_result["status"] == "completed"
        
        # Verify agent calls
        data_validator.validate_provider.assert_called_once()
        enrichment_agent.validate_provider.assert_called_once()
        qa_agent.validate_provider.assert_called_once()
        directory_manager.validate_provider.assert_called_once()
    
    @pytest.mark.asyncio
    async def test_error_handling(self, sample_provider):
        """Test error handling across agents."""
        validator = DataValidator()
        
        # Test with invalid provider data
        invalid_provider = Provider(
            name="",  # Invalid name
            npi="invalid",  # Invalid NPI
            contact=ContactInfo(
                phone="invalid-phone",
                email="invalid-email"
            )
        )
        
        # Should handle errors gracefully
        results = await validator.validate_provider(invalid_provider)
        
        # Should return validation results even for invalid data
        assert len(results) > 0
        
        # Check that errors are captured
        for result in results:
            if not result.is_valid:
                assert len(result.errors) > 0
                assert result.confidence_score < 0.5


class TestAgentPerformance:
    """Test agent performance characteristics."""
    
    @pytest.mark.asyncio
    async def test_concurrent_agent_execution(self, sample_providers):
        """Test concurrent agent execution."""
        validator = DataValidator()
        
        # Test concurrent validation of multiple providers
        tasks = [validator.validate_provider(provider) for provider in sample_providers[:5]]
        
        start_time = datetime.now()
        results = await asyncio.gather(*tasks, return_exceptions=True)
        end_time = datetime.now()
        
        # Should complete in reasonable time
        execution_time = (end_time - start_time).total_seconds()
        assert execution_time < 10.0  # Should complete within 10 seconds
        
        # All tasks should complete (either successfully or with exceptions)
        assert len(results) == 5
    
    @pytest.mark.asyncio
    async def test_memory_usage(self, load_test_data):
        """Test memory usage with large datasets."""
        validator = DataValidator()
        
        # Process large dataset
        results = []
        for provider in load_test_data[:20]:  # Process 20 providers
            result = await validator.validate_provider(provider)
            results.extend(result)
        
        # Should not consume excessive memory
        assert len(results) > 0
        # Memory usage should be reasonable (this is a basic check)
        # In a real test, you'd use memory profiling tools
    
    @pytest.mark.asyncio
    async def test_agent_cleanup(self):
        """Test agent cleanup and resource management."""
        agents = [
            DataValidator(),
            EnrichmentAgent(),
            QAAgent(),
            DirectoryManager()
        ]
        
        # Test cleanup for all agents
        for agent in agents:
            await agent.cleanup()
            # Should not raise any exceptions
        
        # Test that agents can be reused after cleanup
        for agent in agents:
            health = await agent.health_check()
            assert health["healthy"] is True

