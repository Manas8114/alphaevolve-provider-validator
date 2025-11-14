"""
Comprehensive Tests for Alpha Evolve v2.0 FOSS Edition
"""

import pytest
import asyncio
from datetime import datetime
from typing import Dict, Any

from src.agents.evolve_agent import EvolveAgent, EvolveStrategy
from src.agents.recovery_agent import RecoveryAgent, RecoveryAction
from src.services.memory_service import MemoryService
from src.services.graph_service import GraphService
from src.services.llm_explainer import LLMExplainer
from src.services.free_api_validators import FreeAPIValidators


# Fixtures
@pytest.fixture
def sample_provider_data():
    """Sample provider data for testing."""
    return {
        "id": "test_provider_001",
        "name": "Dr. Jane Smith",
        "npi": "1234567890",
        "specialty": "Family Medicine",
        "credentials": "MD",
        "address": "123 Main St, Los Angeles, CA 90001",
        "phone": "(555) 123-4567",
        "email": "jane.smith@example.com",
        "hospital_affiliation": "General Hospital",
        "state": "CA"
    }


@pytest.fixture
def sample_validation_results():
    """Sample validation results for testing."""
    return {
        "overall_confidence": 0.85,
        "field_scores": {
            "npi": {"confidence_score": 0.95, "is_valid": True},
            "phone": {"confidence_score": 0.90, "is_valid": True},
            "email": {"confidence_score": 0.80, "is_valid": True}
        },
        "anomalies": [],
        "recommendations": []
    }


# EvolveAgent Tests
class TestEvolveAgent:
    """Tests for EvolveAgent."""
    
    @pytest.mark.asyncio
    async def test_evolve_agent_initialization(self):
        """Test EvolveAgent initialization."""
        agent = EvolveAgent(data_dir="./test_data")
        assert agent.agent_type == "evolve_agent"
        assert isinstance(agent.current_strategy, EvolveStrategy)
        assert agent.cycle_count == 0
    
    @pytest.mark.asyncio
    async def test_strategy_optimization(self):
        """Test strategy optimization."""
        agent = EvolveAgent(data_dir="./test_data")
        
        # Mock metrics
        metrics = {
            "accuracy": 0.75,
            "avg_latency": 2.5,
            "error_rate": 0.08,
            "confidence_avg": 0.70,
            "throughput": 100,
            "reliability_score": 0.72
        }
        
        # Optimize strategy
        optimized_strategy = await agent._optimize_strategy(metrics)
        
        assert isinstance(optimized_strategy, EvolveStrategy)
        assert 0.5 <= optimized_strategy.confidence_threshold <= 0.9
        assert 1 <= optimized_strategy.min_sources_required <= 4
    
    @pytest.mark.asyncio
    async def test_performance_trend(self):
        """Test performance trend analysis."""
        agent = EvolveAgent(data_dir="./test_data")
        
        # Add sample metrics history
        from src.agents.evolve_agent import EvolveMetrics
        for i in range(5):
            metric = EvolveMetrics(
                cycle_id=i,
                timestamp=datetime.utcnow(),
                accuracy=0.70 + (i * 0.05),
                avg_latency=2.5 - (i * 0.1),
                error_rate=0.1 - (i * 0.01),
                confidence_avg=0.70 + (i * 0.04),
                throughput=100 + (i * 10),
                reliability_score=0.70 + (i * 0.05)
            )
            agent.metrics_history.append(metric)
        
        # Get trend
        trend = agent.get_performance_trend()
        
        assert trend["trend"] == "improving"
        assert trend["accuracy_improvement"] > 0
        assert trend["cycles"] == 5


# RecoveryAgent Tests
class TestRecoveryAgent:
    """Tests for RecoveryAgent."""
    
    @pytest.mark.asyncio
    async def test_recovery_agent_initialization(self):
        """Test RecoveryAgent initialization."""
        agent = RecoveryAgent(max_retry_attempts=3)
        assert agent.agent_type == "recovery_agent"
        assert agent.max_retry_attempts == 3
        assert agent.recovery_stats["total_failures"] == 0
    
    @pytest.mark.asyncio
    async def test_handle_failure(self):
        """Test failure handling."""
        agent = RecoveryAgent()
        
        # Simulate failure
        result = await agent.handle_failure(
            agent_id="test_agent_001",
            agent_type="data_validator",
            task_id="task_001",
            error=Exception("Test error"),
            retry_count=0
        )
        
        assert result.action_taken in [
            RecoveryAction.RETRY,
            RecoveryAction.RESTART,
            RecoveryAction.FALLBACK
        ]
    
    @pytest.mark.asyncio
    async def test_circuit_breaker(self):
        """Test circuit breaker functionality."""
        agent = RecoveryAgent()
        
        # Add multiple failures to trigger circuit breaker
        from src.agents.recovery_agent import FailureEvent
        for i in range(6):
            failure = FailureEvent(
                agent_id=f"agent_{i}",
                agent_type="test_agent",
                task_id=f"task_{i}",
                error_message="Test error",
                error_type="TestError",
                timestamp=datetime.utcnow(),
                retry_count=0,
                severity="medium"
            )
            agent.failure_history.append(failure)
        
        # Check if circuit breaker opens
        should_break = agent._should_circuit_break("test_agent")
        assert should_break == True


# MemoryService Tests
class TestMemoryService:
    """Tests for MemoryService."""
    
    @pytest.mark.asyncio
    async def test_memory_service_initialization(self):
        """Test MemoryService initialization."""
        service = MemoryService(persist_directory="./test_chroma")
        assert service is not None
    
    @pytest.mark.asyncio
    async def test_store_and_recall(self, sample_provider_data, sample_validation_results):
        """Test storing and recalling memories."""
        service = MemoryService(persist_directory="./test_chroma")
        
        # Store memory
        await service.store_validation_memory(
            provider_id="test_001",
            provider_data=sample_provider_data,
            validation_results=sample_validation_results
        )
        
        # Recall similar providers
        similar = await service.recall_similar_providers(sample_provider_data, top_k=5)
        
        # Note: This may return empty if ChromaDB not available
        assert isinstance(similar, list)
    
    @pytest.mark.asyncio
    async def test_validation_insights(self, sample_provider_data):
        """Test validation insights."""
        service = MemoryService(persist_directory="./test_chroma")
        
        insights = await service.get_validation_insights(sample_provider_data)
        
        assert "has_insights" in insights
        assert isinstance(insights, dict)


# GraphService Tests
class TestGraphService:
    """Tests for GraphService."""
    
    @pytest.mark.asyncio
    async def test_graph_service_initialization(self):
        """Test GraphService initialization."""
        service = GraphService()
        assert service is not None
    
    @pytest.mark.asyncio
    async def test_add_provider(self, sample_provider_data):
        """Test adding provider to graph."""
        service = GraphService()
        
        await service.add_provider("test_001", sample_provider_data)
        
        stats = service.get_graph_stats()
        assert isinstance(stats, dict)
    
    @pytest.mark.asyncio
    async def test_find_duplicates(self, sample_provider_data):
        """Test duplicate detection."""
        service = GraphService()
        
        # Add some providers
        await service.add_provider("prov_001", sample_provider_data)
        await service.add_provider("prov_002", {**sample_provider_data, "id": "prov_002"})
        
        # Find duplicates
        duplicates = await service.find_duplicate_providers(threshold=0.7)
        
        assert isinstance(duplicates, list)
    
    @pytest.mark.asyncio
    async def test_graph_queries(self, sample_provider_data):
        """Test graph queries."""
        service = GraphService()
        
        await service.add_provider("test_001", sample_provider_data)
        
        # Query by specialty
        results = await service.query_graph("specialty", {"specialty": "Family Medicine"})
        assert isinstance(results, list)


# LLMExplainer Tests
class TestLLMExplainer:
    """Tests for LLMExplainer."""
    
    @pytest.mark.asyncio
    async def test_llm_explainer_initialization(self):
        """Test LLMExplainer initialization."""
        explainer = LLMExplainer()
        assert explainer is not None
        
        status = explainer.get_status()
        assert "mode" in status
    
    @pytest.mark.asyncio
    async def test_explain_validation(self, sample_provider_data, sample_validation_results):
        """Test validation explanation."""
        explainer = LLMExplainer()
        
        explanation = await explainer.explain_validation_result(
            sample_provider_data,
            sample_validation_results
        )
        
        assert isinstance(explanation, str)
        assert len(explanation) > 0
    
    @pytest.mark.asyncio
    async def test_answer_question(self):
        """Test answering questions."""
        explainer = LLMExplainer()
        
        answer = await explainer.answer_question(
            "Why is the confidence score low?",
            {"confidence": 0.4, "sources": 1}
        )
        
        assert isinstance(answer, str)
        assert len(answer) > 0
    
    @pytest.mark.asyncio
    async def test_summarize_anomalies(self):
        """Test anomaly summarization."""
        explainer = LLMExplainer()
        
        anomalies = [
            {"type": "missing_data", "field": "email", "severity": "medium"},
            {"type": "low_confidence", "field": "phone", "severity": "low"}
        ]
        
        summary = await explainer.summarize_anomalies(anomalies)
        
        assert isinstance(summary, str)
        assert len(summary) > 0


# FreeAPIValidators Tests
class TestFreeAPIValidators:
    """Tests for FreeAPIValidators."""
    
    @pytest.mark.asyncio
    async def test_validators_initialization(self):
        """Test validators initialization."""
        validators = FreeAPIValidators()
        assert validators is not None
        
        status = validators.get_status()
        assert "all_free" in status
        assert status["no_api_keys_required"] == True
    
    @pytest.mark.asyncio
    async def test_phone_validation(self):
        """Test phone validation."""
        validators = FreeAPIValidators()
        
        result = await validators.validate_phone("(555) 123-4567")
        
        assert "is_valid" in result
        assert "source" in result
        assert "free" in result["source"].lower()
    
    @pytest.mark.asyncio
    async def test_email_validation(self):
        """Test email validation."""
        validators = FreeAPIValidators()
        
        result = await validators.validate_email("test@example.com")
        
        assert "is_valid" in result
        assert "source" in result
    
    @pytest.mark.asyncio
    async def test_geocoding(self):
        """Test address geocoding."""
        validators = FreeAPIValidators()
        
        result = await validators.geocode_address("1600 Amphitheatre Parkway, Mountain View, CA")
        
        assert "success" in result
        assert "source" in result
    
    @pytest.mark.asyncio
    async def test_address_normalization(self):
        """Test address normalization."""
        validators = FreeAPIValidators()
        
        result = await validators.normalize_address("123  main   street")
        
        assert "normalized" in result
        assert isinstance(result["normalized"], str)


# Integration Tests
class TestIntegration:
    """Integration tests for Alpha Evolve v2.0."""
    
    @pytest.mark.asyncio
    async def test_full_validation_workflow(self, sample_provider_data):
        """Test full validation workflow."""
        # Initialize services
        validators = FreeAPIValidators()
        memory_service = MemoryService(persist_directory="./test_chroma")
        graph_service = GraphService()
        
        # Validate phone
        phone_result = await validators.validate_phone(sample_provider_data["phone"])
        assert "is_valid" in phone_result
        
        # Validate email
        email_result = await validators.validate_email(sample_provider_data["email"])
        assert "is_valid" in email_result
        
        # Store in memory
        validation_results = {
            "overall_confidence": 0.85,
            "phone": phone_result,
            "email": email_result
        }
        
        await memory_service.store_validation_memory(
            sample_provider_data["id"],
            sample_provider_data,
            validation_results
        )
        
        # Add to graph
        await graph_service.add_provider(sample_provider_data["id"], sample_provider_data)
        
        # Verify storage
        graph_stats = graph_service.get_graph_stats()
        assert graph_stats.get("total_nodes", 0) > 0
    
    @pytest.mark.asyncio
    async def test_evolve_and_recover_workflow(self):
        """Test evolve and recovery workflow."""
        evolve_agent = EvolveAgent(data_dir="./test_data")
        recovery_agent = RecoveryAgent()
        
        # Simulate validation cycle
        validation_results = [
            {"is_valid": True, "confidence_score": 0.85, "latency": 1.2, "has_errors": False},
            {"is_valid": True, "confidence_score": 0.90, "latency": 1.0, "has_errors": False},
            {"is_valid": False, "confidence_score": 0.40, "latency": 2.5, "has_errors": True}
        ]
        
        # Analyze and evolve
        analysis = await evolve_agent.analyze_and_evolve(validation_results)
        
        assert "current_metrics" in analysis
        assert "needs_optimization" in analysis
        
        # Handle failure
        recovery_result = await recovery_agent.handle_failure(
            "test_agent", "validator", "task_001", Exception("Test"), 0
        )
        
        assert recovery_result.action_taken is not None


# Run tests
if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])


