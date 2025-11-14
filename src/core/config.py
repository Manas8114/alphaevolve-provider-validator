"""
Configuration management for the healthcare provider validation system.
"""

import os
from typing import Optional, Dict, Any
from pydantic import Field
from pydantic_settings import BaseSettings
from pathlib import Path


class Config(BaseSettings):
    """System configuration settings."""
    
    # Application settings
    app_name: str = "Healthcare Provider Validation System"
    app_version: str = "1.0.0"
    debug: bool = Field(default=False, env="DEBUG")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    
    # Database settings
    database_url: str = Field(default="sqlite:///./healthcare_providers.db", env="DATABASE_URL")
    database_pool_size: int = Field(default=10, env="DATABASE_POOL_SIZE")
    database_max_overflow: int = Field(default=20, env="DATABASE_MAX_OVERFLOW")
    
    # Redis settings for caching
    redis_url: str = Field(default="redis://localhost:6379/0", env="REDIS_URL")
    cache_ttl: int = Field(default=3600, env="CACHE_TTL")  # 1 hour
    
    # API Keys
    openai_api_key: Optional[str] = Field(default=None, env="OPENAI_API_KEY")
    google_maps_api_key: Optional[str] = Field(default=None, env="GOOGLE_MAPS_API_KEY")
    twilio_api_key: Optional[str] = Field(default=None, env="TWILIO_API_KEY")
    twilio_account_sid: Optional[str] = Field(default=None, env="TWILIO_ACCOUNT_SID")
    
    # Rate limiting
    max_requests_per_minute: int = Field(default=60, env="MAX_REQUESTS_PER_MINUTE")
    max_concurrent_requests: int = Field(default=10, env="MAX_CONCURRENT_REQUESTS")
    
    # Validation settings
    confidence_threshold: float = Field(default=0.7, env="CONFIDENCE_THRESHOLD")
    max_retry_attempts: int = Field(default=3, env="MAX_RETRY_ATTEMPTS")
    request_timeout: int = Field(default=30, env="REQUEST_TIMEOUT")
    
    # Agent settings
    max_agents: int = Field(default=5, env="MAX_AGENTS")
    agent_timeout: int = Field(default=300, env="AGENT_TIMEOUT")  # 5 minutes
    
    # Dashboard settings
    dashboard_port: int = Field(default=8501, env="DASHBOARD_PORT")
    dashboard_host: str = Field(default="localhost", env="DASHBOARD_HOST")
    
    # Data paths
    data_dir: Path = Field(default=Path("./data"), env="DATA_DIR")
    output_dir: Path = Field(default=Path("./data/output"), env="OUTPUT_DIR")
    reports_dir: Path = Field(default=Path("./data/output/reports"), env="REPORTS_DIR")
    
    # NPI Registry settings
    npi_registry_base_url: str = "https://npiregistry.cms.hhs.gov/api/"
    npi_registry_timeout: int = 30
    
    # Google Maps settings
    maps_base_url: str = "https://maps.googleapis.com/maps/api/"
    maps_timeout: int = 30
    
    # Twilio settings
    twilio_base_url: str = "https://lookups.twilio.com/v1/"
    twilio_timeout: int = 30
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
        extra = "ignore"  # Ignore extra fields from .env
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Ensure directories exist
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.reports_dir.mkdir(parents=True, exist_ok=True)
    
    @property
    def api_keys_configured(self) -> bool:
        """Check if all required API keys are configured."""
        return all([
            self.openai_api_key,
            self.google_maps_api_key,
            self.twilio_api_key,
            self.twilio_account_sid
        ])
    
    def get_api_config(self, service: str) -> Dict[str, Any]:
        """Get API configuration for a specific service."""
        configs = {
            "openai": {
                "api_key": self.openai_api_key,
                "timeout": 30,
                "max_retries": 3
            },
            "google_maps": {
                "api_key": self.google_maps_api_key,
                "base_url": self.maps_base_url,
                "timeout": self.maps_timeout
            },
            "twilio": {
                "api_key": self.twilio_api_key,
                "account_sid": self.twilio_account_sid,
                "base_url": self.twilio_base_url,
                "timeout": self.twilio_timeout
            },
            "npi_registry": {
                "base_url": self.npi_registry_base_url,
                "timeout": self.npi_registry_timeout
            }
        }
        return configs.get(service, {})


# Global configuration instance
config = Config()
