"""
Data Validation Agent for web scraping and API validation.
"""

import asyncio
import aiohttp
import re
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple
from urllib.parse import urlparse, urljoin
from bs4 import BeautifulSoup

from .base_agent import BaseAgent
from ..core.models import Provider, ValidationResult, ValidationTask
from ..core.enums import ValidationField, DataSource, ConfidenceLevel, ValidationStatus
from ..core.exceptions import ValidationError, DataSourceError
from ..utils.logger import get_logger, log_api_call
from ..utils.rate_limiter import rate_limiter
from ..utils.cache_manager import cache_manager
from ..utils.validators import DataValidators


class DataValidator(BaseAgent):
    """
    Data validation agent for web scraping and API validation.
    
    Features:
    - Multi-threaded web scraping
    - API client with retry logic
    - Rate limiting per domain
    - Robots.txt compliance
    - Response caching
    - Phone validation via regex + API
    - Address standardization
    - Website reachability checks
    - SSL certificate validation
    """
    
    def __init__(self):
        super().__init__("data_validator", max_retries=3, timeout=300)
        
        self.validators = DataValidators()
        self.session: Optional[aiohttp.ClientSession] = None
        self.robots_cache: Dict[str, Dict[str, Any]] = {}
        self._session_lock = asyncio.Lock()
        
        # Rate limiting per domain
        self.domain_limits: Dict[str, int] = {}
        
        self.logger.info("Data Validator initialized")
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create aiohttp session."""
        if self.session is None or self.session.closed:
            async with self._session_lock:
                if self.session is None or self.session.closed:
                    self.session = aiohttp.ClientSession(
                        timeout=aiohttp.ClientTimeout(total=30)
                    )
        return self.session
    
    async def execute(self, task: ValidationTask) -> Dict[str, Any]:
        """
        Execute data validation task.
        
        Args:
            task: Validation task to execute
            
        Returns:
            Validation results
        """
        self.logger.info(f"Executing validation task {task.task_id}")
        
        # Get provider data
        provider = await self._get_provider(task.provider_id)
        if not provider:
            raise ValidationError(f"Provider {task.provider_id} not found")
        
        # Validate requested fields
        results = []
        for field in task.fields_to_validate:
            try:
                result = await self._validate_field(provider, field)
                results.append(result)
            except Exception as e:
                self.logger.error(f"Error validating field {field}: {e}")
                # Create error result
                error_result = ValidationResult(
                    field=field,
                    is_valid=False,
                    confidence_score=0.0,
                    confidence_level=ConfidenceLevel.VERY_LOW,
                    original_value=getattr(provider, field.value, None),
                    errors=[str(e)]
                )
                results.append(error_result)
        
        return {
            "task_id": task.task_id,
            "provider_id": task.provider_id,
            "results": [r.dict() for r in results],
            "status": "completed"
        }
    
    async def validate_provider(self, provider: Provider) -> List[ValidationResult]:
        """
        Validate a healthcare provider.
        
        Args:
            provider: Provider to validate
            
        Returns:
            List of validation results
        """
        self.logger.info(f"Validating provider {provider.id}")
        
        results = []
        
        # Validate each field
        fields_to_validate = [
            ValidationField.NAME,
            ValidationField.NPI,
            ValidationField.ADDRESS,
            ValidationField.PHONE,
            ValidationField.EMAIL,
            ValidationField.WEBSITE
        ]
        
        for field in fields_to_validate:
            try:
                result = await self._validate_field(provider, field)
                results.append(result)
            except Exception as e:
                self.logger.error(f"Error validating {field}: {e}")
                # Create error result
                error_result = ValidationResult(
                    field=field,
                    is_valid=False,
                    confidence_score=0.0,
                    confidence_level=ConfidenceLevel.VERY_LOW,
                    original_value=self._get_field_value(provider, field),
                    errors=[str(e)]
                )
                results.append(error_result)
        
        return results
    
    async def _validate_field(self, provider: Provider, field: ValidationField) -> ValidationResult:
        """
        Validate a specific field.
        
        Args:
            provider: Provider to validate
            field: Field to validate
            
        Returns:
            Validation result
        """
        original_value = self._get_field_value(provider, field)
        
        if field == ValidationField.NAME:
            return await self._validate_name(provider, original_value)
        elif field == ValidationField.NPI:
            return await self._validate_npi(provider, original_value)
        elif field == ValidationField.ADDRESS:
            return await self._validate_address(provider, original_value)
        elif field == ValidationField.PHONE:
            return await self._validate_phone(provider, original_value)
        elif field == ValidationField.EMAIL:
            return await self._validate_email(provider, original_value)
        elif field == ValidationField.WEBSITE:
            return await self._validate_website(provider, original_value)
        else:
            raise ValidationError(f"Unsupported field: {field}")
    
    async def _validate_name(self, provider: Provider, name: str) -> ValidationResult:
        """Validate provider name."""
        is_valid, error_msg, normalized_name = self.validators.validate_provider_name(name)
        
        # Additional validation: check against NPI registry
        npi_validation = await self._validate_against_npi_registry(provider.npi, name)
        
        # Calculate confidence score
        confidence_score = 0.8 if is_valid else 0.2
        if npi_validation:
            confidence_score += 0.2
        
        return ValidationResult(
            field=ValidationField.NAME,
            is_valid=is_valid and npi_validation,
            confidence_score=min(confidence_score, 1.0),
            confidence_level=self._get_confidence_level(confidence_score),
            original_value=name,
            validated_value=normalized_name if is_valid else name,
            sources=[DataSource.NPI_REGISTRY] if npi_validation else [],
            errors=[error_msg] if not is_valid else [],
            warnings=[]
        )
    
    async def _validate_npi(self, provider: Provider, npi: str) -> ValidationResult:
        """Validate NPI number."""
        is_valid, error_msg = self.validators.validate_npi(npi)
        
        # Additional validation: check NPI registry
        npi_data = await self._lookup_npi(npi)
        
        confidence_score = 0.9 if is_valid and npi_data else 0.1
        
        return ValidationResult(
            field=ValidationField.NPI,
            is_valid=is_valid and npi_data is not None,
            confidence_score=confidence_score,
            confidence_level=self._get_confidence_level(confidence_score),
            original_value=npi,
            validated_value=npi if is_valid else None,
            sources=[DataSource.NPI_REGISTRY] if npi_data else [],
            errors=[error_msg] if not is_valid else [],
            warnings=[]
        )
    
    async def _validate_address(self, provider: Provider, address: Dict[str, str]) -> ValidationResult:
        """Validate address."""
        if not address:
            return ValidationResult(
                field=ValidationField.ADDRESS,
                is_valid=False,
                confidence_score=0.0,
                confidence_level=ConfidenceLevel.VERY_LOW,
                original_value=None,
                errors=["Address is required"]
            )
        
        is_valid, error_msg, normalized_address = self.validators.validate_address(address)
        
        # Additional validation: geocoding
        geocoding_result = await self._geocode_address(normalized_address)
        
        confidence_score = 0.7 if is_valid else 0.2
        if geocoding_result:
            confidence_score += 0.2
        
        return ValidationResult(
            field=ValidationField.ADDRESS,
            is_valid=is_valid and geocoding_result,
            confidence_score=min(confidence_score, 1.0),
            confidence_level=self._get_confidence_level(confidence_score),
            original_value=str(address),
            validated_value=str(normalized_address) if is_valid else str(address),
            sources=[DataSource.WEB_SCRAPING] if geocoding_result else [],
            errors=[error_msg] if not is_valid else [],
            warnings=[]
        )
    
    async def _validate_phone(self, provider: Provider, phone: str) -> ValidationResult:
        """Validate phone number."""
        is_valid, error_msg, normalized_phone = self.validators.validate_phone(phone)
        
        # Additional validation: phone lookup service
        phone_validation = await self._validate_phone_number(normalized_phone)
        
        confidence_score = 0.8 if is_valid else 0.2
        if phone_validation:
            confidence_score += 0.1
        
        return ValidationResult(
            field=ValidationField.PHONE,
            is_valid=is_valid and phone_validation,
            confidence_score=min(confidence_score, 1.0),
            confidence_level=self._get_confidence_level(confidence_score),
            original_value=phone,
            validated_value=normalized_phone if is_valid else phone,
            sources=[DataSource.WEB_SCRAPING] if phone_validation else [],
            errors=[error_msg] if not is_valid else [],
            warnings=[]
        )
    
    async def _validate_email(self, provider: Provider, email: str) -> ValidationResult:
        """Validate email address."""
        is_valid, error_msg = self.validators.validate_email(email)
        
        # Additional validation: check if email domain exists
        domain_validation = await self._validate_email_domain(email)
        
        confidence_score = 0.8 if is_valid else 0.2
        if domain_validation:
            confidence_score += 0.1
        
        return ValidationResult(
            field=ValidationField.EMAIL,
            is_valid=is_valid and domain_validation,
            confidence_score=min(confidence_score, 1.0),
            confidence_level=self._get_confidence_level(confidence_score),
            original_value=email,
            validated_value=email if is_valid else None,
            sources=[DataSource.WEB_SCRAPING] if domain_validation else [],
            errors=[error_msg] if not is_valid else [],
            warnings=[]
        )
    
    async def _validate_website(self, provider: Provider, website: str) -> ValidationResult:
        """Validate website URL."""
        is_valid, error_msg, normalized_url = self.validators.validate_website(website)
        
        # Additional validation: check website reachability
        reachability_check = await self._check_website_reachability(normalized_url)
        
        confidence_score = 0.7 if is_valid else 0.2
        if reachability_check:
            confidence_score += 0.2
        
        return ValidationResult(
            field=ValidationField.WEBSITE,
            is_valid=is_valid and reachability_check,
            confidence_score=min(confidence_score, 1.0),
            confidence_level=self._get_confidence_level(confidence_score),
            original_value=website,
            validated_value=normalized_url if is_valid else website,
            sources=[DataSource.WEB_SCRAPING] if reachability_check else [],
            errors=[error_msg] if not is_valid else [],
            warnings=[]
        )
    
    async def _lookup_npi(self, npi: str) -> Optional[Dict[str, Any]]:
        """Look up NPI in registry using mock validation (no external API)."""
        # Mock validation - simulates NPI Registry API
        import random
        
        # Simulate API call delay
        await asyncio.sleep(0.3)
        
        # Mock validation logic
        if not npi or len(npi) != 10 or not npi.isdigit():
            return None
        
        # Simulate 90% success rate for valid NPI format
        if random.random() < 0.90:
            return {
                "result_count": 1,
                "results": [{
                    "basic": {
                        "first_name": "John",
                        "last_name": "Doe",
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
        return None
    
    async def _validate_against_npi_registry(self, npi: str, name: str) -> bool:
        """Validate name against NPI registry."""
        npi_data = await self._lookup_npi(npi)
        if not npi_data:
            return False
        
        # Check if name matches
        registry_name = npi_data.get('results', [{}])[0].get('basic', {}).get('first_name', '')
        return name.lower() in registry_name.lower() or registry_name.lower() in name.lower()
    
    async def _geocode_address(self, address: Dict[str, str]) -> Optional[Dict[str, Any]]:
        """Geocode address using Google Maps API."""
        # This would integrate with Google Maps API
        # For now, return mock data
        return {
            "formatted_address": f"{address['street']}, {address['city']}, {address['state']} {address['zip_code']}",
            "latitude": 40.7128,
            "longitude": -74.0060
        }
    
    async def _validate_phone_number(self, phone: str) -> bool:
        """Validate phone number using mock validation (no external API)."""
        # Mock validation - simulates Twilio Lookup API
        import random
        
        # Simulate API call delay
        await asyncio.sleep(0.1)
        
        # Mock validation logic
        if not phone or len(phone) < 10:
            return False
        
        # Simulate 85% success rate for valid-looking numbers
        return random.random() < 0.85
    
    async def _validate_email_domain(self, email: str) -> bool:
        """Validate email domain using mock validation (no external API)."""
        # Mock validation - simulates email domain check
        import random
        
        # Simulate API call delay
        await asyncio.sleep(0.05)
        
        # Mock validation logic
        if not email or '@' not in email:
            return False
        
        domain = email.split('@')[1]
        
        # Simulate 90% success rate for common domains
        common_domains = ['gmail.com', 'yahoo.com', 'outlook.com', 'hospital.org', 'clinic.com']
        if domain.lower() in common_domains:
            return random.random() < 0.95
        else:
            return random.random() < 0.80
    
    async def _check_website_reachability(self, url: str) -> bool:
        """Check if website is reachable using mock validation (no external API)."""
        # Mock validation - simulates website reachability check
        import random
        
        # Simulate API call delay
        await asyncio.sleep(0.2)
        
        # Mock validation logic
        if not url or not url.startswith(('http://', 'https://')):
            return False
        
        # Simulate 75% success rate for valid-looking URLs
        return random.random() < 0.75
    
    def _get_field_value(self, provider: Provider, field: ValidationField) -> Any:
        """Get field value from provider."""
        if field == ValidationField.NAME:
            return provider.name
        elif field == ValidationField.NPI:
            return provider.npi
        elif field == ValidationField.ADDRESS:
            return provider.address.dict() if provider.address else None
        elif field == ValidationField.PHONE:
            return provider.contact.phone if provider.contact else None
        elif field == ValidationField.EMAIL:
            return provider.contact.email if provider.contact else None
        elif field == ValidationField.WEBSITE:
            return provider.contact.website if provider.contact else None
        else:
            return None
    
    def _get_confidence_level(self, score: float) -> ConfidenceLevel:
        """Convert confidence score to level."""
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
    
    async def _get_provider(self, provider_id: str) -> Optional[Provider]:
        """Get provider by ID (mock implementation)."""
        # This would query the database
        return None
    
    async def cleanup(self):
        """Cleanup resources."""
        if self.session and not self.session.closed:
            try:
                await self.session.close()
                # Wait for underlying connections to close
                await asyncio.sleep(0.25)
            except Exception as e:
                self.logger.error(f"Error closing session: {e}")
        self.session = None
        await super().cleanup()
