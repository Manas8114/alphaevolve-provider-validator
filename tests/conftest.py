"""
Pytest configuration and fixtures for the Healthcare Provider Validation System.
"""

import pytest
import asyncio
import tempfile
import os
from datetime import datetime
from typing import Dict, Any, List
from unittest.mock import Mock, AsyncMock

from src.core.models import Provider, Address, ContactInfo, ValidationResult
from src.core.enums import ValidationStatus, ValidationField, DataSource, ConfidenceLevel
from src.core.database import DatabaseManager
from src.agents.base_agent import BaseAgent
from src.agents.master_orchestrator import MasterOrchestrator
from src.agents.data_validator import DataValidator
from src.agents.enrichment_agent import EnrichmentAgent
from src.agents.qa_agent import QAAgent
from src.agents.directory_manager import DirectoryManager


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def temp_db():
    """Create a temporary database for testing."""
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
        db_path = tmp.name
    
    # Create database manager with temp database
    db_manager = DatabaseManager()
    db_manager.engine = db_manager.engine.__class__(f"sqlite:///{db_path}")
    db_manager._create_tables()
    
    yield db_manager
    
    # Cleanup
    os.unlink(db_path)


@pytest.fixture
def sample_provider():
    """Create a sample provider for testing."""
    return Provider(
        name="Dr. Sarah Johnson",
        npi="1234567890",
        specialty="Family Medicine",
        credentials="MD",
        license_number="MD123456",
        address=Address(
            street="123 Main St",
            city="New York",
            state="NY",
            zip_code="10001",
            country="US"
        ),
        contact=ContactInfo(
            phone="(555) 123-4567",
            email="sarah.johnson@example.com",
            website="https://www.drsarahjohnson.com"
        ),
        hospital_affiliation="General Hospital",
        board_certifications=["Family Medicine", "Internal Medicine"]
    )


@pytest.fixture
def sample_providers():
    """Create multiple sample providers for testing."""
    providers = []
    
    specialties = ["Family Medicine", "Internal Medicine", "Cardiology", "Dermatology", "Pediatrics"]
    cities = ["New York", "Los Angeles", "Chicago", "Houston", "Phoenix"]
    states = ["NY", "CA", "IL", "TX", "AZ"]
    
    for i in range(10):
        provider = Provider(
            name=f"Dr. Test Provider {i+1}",
            npi=f"123456789{i}",
            specialty=specialties[i % len(specialties)],
            credentials="MD",
            license_number=f"MD{i+1:06d}",
            address=Address(
                street=f"{100+i} Test St",
                city=cities[i % len(cities)],
                state=states[i % len(states)],
                zip_code=f"{10000+i}",
                country="US"
            ),
            contact=ContactInfo(
                phone=f"(555) 123-{i:04d}",
                email=f"test{i+1}@example.com",
                website=f"https://www.test{i+1}.com"
            ),
            hospital_affiliation=f"Hospital {i+1}",
            board_certifications=["Test Certification"]
        )
        providers.append(provider)
    
    return providers


@pytest.fixture
def sample_validation_result():
    """Create a sample validation result for testing."""
    return ValidationResult(
        field=ValidationField.NAME,
        is_valid=True,
        confidence_score=0.87,
        confidence_level=ConfidenceLevel.HIGH,
        original_value="Dr. Sarah J. Johnson",
        validated_value="Dr. Sarah Johnson",
        sources=[DataSource.NPI_REGISTRY],
        errors=[],
        warnings=["Name standardized"]
    )


@pytest.fixture
def mock_api_responses():
    """Mock API responses for testing."""
    return {
        "npi_registry": {
            "status": 200,
            "data": {
                "results": [{
                    "basic": {
                        "first_name": "Sarah",
                        "last_name": "Johnson",
                        "credential": "MD"
                    },
                    "addresses": [{
                        "address_1": "123 Main St",
                        "city": "New York",
                        "state": "NY",
                        "postal_code": "10001"
                    }],
                    "taxonomies": [{
                        "code": "207Q00000X",
                        "desc": "Family Medicine",
                        "primary": True
                    }]
                }]
            }
        },
        "google_maps": {
            "status": 200,
            "data": {
                "results": [{
                    "formatted_address": "123 Main St, New York, NY 10001, USA",
                    "geometry": {
                        "location": {
                            "lat": 40.7128,
                            "lng": -74.0060
                        }
                    }
                }]
            }
        },
        "twilio": {
            "status": 200,
            "data": {
                "phone_number": "+15551234567",
                "country_code": "US",
                "carrier": {
                    "name": "Verizon"
                }
            }
        }
    }


@pytest.fixture
def mock_agents():
    """Create mock agents for testing."""
    return {
        "master_orchestrator": Mock(spec=MasterOrchestrator),
        "data_validator": Mock(spec=DataValidator),
        "enrichment_agent": Mock(spec=EnrichmentAgent),
        "qa_agent": Mock(spec=QAAgent),
        "directory_manager": Mock(spec=DirectoryManager)
    }


@pytest.fixture
def mock_services():
    """Create mock services for testing."""
    return {
        "npi_service": AsyncMock(),
        "maps_service": AsyncMock(),
        "phone_validator": AsyncMock(),
        "scraper_service": AsyncMock(),
        "llm_service": AsyncMock()
    }


@pytest.fixture
def test_config():
    """Test configuration."""
    return {
        "database_url": "sqlite:///:memory:",
        "redis_url": "redis://localhost:6379/1",
        "log_level": "DEBUG",
        "max_retries": 3,
        "timeout": 30,
        "api_keys": {
            "openai": "test-key",
            "google_maps": "test-key",
            "twilio": "test-key"
        }
    }


@pytest.fixture
def performance_metrics():
    """Performance testing metrics."""
    return {
        "max_response_time": 5.0,  # seconds
        "max_memory_usage": 512,   # MB
        "min_throughput": 10,      # requests per second
        "max_error_rate": 0.01     # 1%
    }


@pytest.fixture
def load_test_data():
    """Generate load test data."""
    providers = []
    
    for i in range(100):  # 100 providers for load testing
        provider = Provider(
            name=f"Load Test Provider {i+1}",
            npi=f"987654321{i:01d}",
            specialty="Test Specialty",
            credentials="MD",
            license_number=f"LT{i+1:06d}",
            address=Address(
                street=f"{1000+i} Load Test St",
                city="Test City",
                state="TS",
                zip_code=f"{90000+i}",
                country="US"
            ),
            contact=ContactInfo(
                phone=f"(555) 999-{i:04d}",
                email=f"loadtest{i+1}@example.com",
                website=f"https://www.loadtest{i+1}.com"
            )
        )
        providers.append(provider)
    
    return providers


# Async test utilities
@pytest.fixture
def async_test():
    """Decorator for async tests."""
    def decorator(func):
        return pytest.mark.asyncio(func)
    return decorator


# Database test utilities
@pytest.fixture
def db_session(temp_db):
    """Database session for testing."""
    return temp_db.get_session()


# Mock external dependencies
@pytest.fixture(autouse=True)
def mock_external_apis(monkeypatch):
    """Mock all external API calls."""
    async def mock_api_call(*args, **kwargs):
        return {"status": "success", "data": "mocked"}
    
    # Mock aiohttp calls
    monkeypatch.setattr("aiohttp.ClientSession.get", mock_api_call)
    monkeypatch.setattr("aiohttp.ClientSession.post", mock_api_call)
    
    # Mock requests calls
    monkeypatch.setattr("requests.get", lambda *args, **kwargs: Mock(status_code=200, json=lambda: {"status": "success"}))
    monkeypatch.setattr("requests.post", lambda *args, **kwargs: Mock(status_code=200, json=lambda: {"status": "success"}))


# Test data generators
@pytest.fixture
def generate_providers():
    """Generate test providers with various configurations."""
    def _generate(count=10, error_rate=0.2):
        providers = []
        
        for i in range(count):
            # Introduce errors based on error_rate
            has_errors = i < int(count * error_rate)
            
            provider = Provider(
                name=f"Test Provider {i+1}" + (" (Error)" if has_errors else ""),
                npi=f"123456789{i:01d}",
                specialty="Test Specialty",
                credentials="MD",
                license_number=f"TEST{i+1:06d}",
                address=Address(
                    street=f"{100+i} Test Street",
                    city="Test City",
                    state="TS",
                    zip_code=f"{10000+i}",
                    country="US"
                ),
                contact=ContactInfo(
                    phone=f"(555) 123-{i:04d}",
                    email=f"test{i+1}@example.com" if not has_errors else "invalid-email",
                    website=f"https://test{i+1}.com" if not has_errors else "invalid-website"
                ),
                validation_status=ValidationStatus.PENDING
            )
            providers.append(provider)
        
        return providers
    
    return _generate


# Performance testing fixtures
@pytest.fixture
def performance_timer():
    """Timer for performance testing."""
    import time
    
    class PerformanceTimer:
        def __init__(self):
            self.start_time = None
            self.end_time = None
        
        def start(self):
            self.start_time = time.time()
        
        def stop(self):
            self.end_time = time.time()
        
        @property
        def elapsed(self):
            if self.start_time and self.end_time:
                return self.end_time - self.start_time
            return None
    
    return PerformanceTimer()


# Memory usage tracking
@pytest.fixture
def memory_tracker():
    """Memory usage tracker for testing."""
    import psutil
    import os
    
    class MemoryTracker:
        def __init__(self):
            self.process = psutil.Process(os.getpid())
            self.initial_memory = None
            self.peak_memory = None
        
        def start(self):
            self.initial_memory = self.process.memory_info().rss / 1024 / 1024  # MB
            self.peak_memory = self.initial_memory
        
        def update(self):
            current_memory = self.process.memory_info().rss / 1024 / 1024  # MB
            if current_memory > self.peak_memory:
                self.peak_memory = current_memory
        
        @property
        def memory_usage(self):
            if self.initial_memory:
                return self.peak_memory - self.initial_memory
            return 0
    
    return MemoryTracker()

