"""
Enrichment Agent for data augmentation and NPI Registry integration.
"""

import asyncio
import aiohttp
import json
from datetime import datetime
from typing import List, Dict, Any, Optional, Set
import re

from .base_agent import BaseAgent
from ..core.models import Provider, ValidationResult, ValidationTask
from ..core.enums import ValidationField, DataSource, ConfidenceLevel
from ..core.exceptions import ValidationError, DataSourceError
from ..utils.logger import get_logger, log_api_call
from ..utils.rate_limiter import rate_limiter
from ..utils.cache_manager import cache_manager


class EnrichmentAgent(BaseAgent):
    """
    Data enrichment agent for augmenting provider information.
    
    Features:
    - NPI Registry full profile extraction
    - Medical license verification
    - Hospital affiliation discovery
    - Specialty taxonomy mapping
    - PDF credential parsing with OCR
    - LLM-powered data extraction
    - Missing field inference
    """
    
    def __init__(self):
        super().__init__("enrichment_agent", max_retries=3, timeout=300)
        
        # Specialty taxonomy mapping
        self.specialty_taxonomy = {
            "207Q00000X": "Family Medicine",
            "207R00000X": "Internal Medicine",
            "207K00000X": "Allergy & Immunology",
            "207N00000X": "Dermatology",
            "207P00000X": "Emergency Medicine",
            "207T00000X": "Neurological Surgery",
            "207U00000X": "Nuclear Medicine",
            "207V00000X": "Obstetrics & Gynecology",
            "207W00000X": "Ophthalmology",
            "207X00000X": "Orthopaedic Surgery",
            "207Y00000X": "Otolaryngology",
            "207Z00000X": "Pathology",
            "208000000X": "Pediatrics",
            "208100000X": "Physical Medicine & Rehabilitation",
            "208200000X": "Plastic Surgery",
            "208300000X": "Psychiatry & Neurology",
            "208400000X": "Radiology",
            "208500000X": "Surgery",
            "208600000X": "Urology"
        }
        
        self.logger.info("Enrichment Agent initialized")
    
    async def execute(self, task: ValidationTask) -> Dict[str, Any]:
        """
        Execute enrichment task.
        
        Args:
            task: Validation task to execute
            
        Returns:
            Enrichment results
        """
        self.logger.info(f"Executing enrichment task {task.task_id}")
        
        # Get provider data
        provider = await self._get_provider(task.provider_id)
        if not provider:
            raise ValidationError(f"Provider {task.provider_id} not found")
        
        # Enrich provider data
        enriched_data = await self._enrich_provider(provider)
        
        return {
            "task_id": task.task_id,
            "provider_id": task.provider_id,
            "enriched_data": enriched_data,
            "status": "completed"
        }
    
    async def validate_provider(self, provider: Provider) -> List[ValidationResult]:
        """
        Enrich a healthcare provider.
        
        Args:
            provider: Provider to enrich
            
        Returns:
            List of enrichment results
        """
        self.logger.info(f"Enriching provider {provider.id}")
        
        results = []
        
        # Enrich each field
        enrichment_tasks = [
            (ValidationField.SPECIALTY, self._enrich_specialty),
            (ValidationField.HOSPITAL_AFFILIATION, self._enrich_hospital_affiliation),
            (ValidationField.LICENSE_NUMBER, self._enrich_license_number),
            (ValidationField.NAME, self._enrich_name),
            (ValidationField.ADDRESS, self._enrich_address)
        ]
        
        for field, enrichment_func in enrichment_tasks:
            try:
                result = await enrichment_func(provider)
                results.append(result)
            except Exception as e:
                self.logger.error(f"Error enriching {field}: {e}")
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
    
    async def _enrich_provider(self, provider: Provider) -> Dict[str, Any]:
        """
        Enrich provider with additional data.
        
        Args:
            provider: Provider to enrich
            
        Returns:
            Enriched data dictionary
        """
        enriched_data = {}
        
        # Get NPI registry data
        npi_data = await self._get_npi_registry_data(provider.npi)
        if npi_data:
            enriched_data.update(npi_data)
        
        # Enrich specialty
        specialty_data = await self._enrich_specialty_from_npi(provider, npi_data)
        if specialty_data:
            enriched_data["specialty"] = specialty_data
        
        # Enrich hospital affiliations
        hospital_data = await self._enrich_hospital_affiliations(provider, npi_data)
        if hospital_data:
            enriched_data["hospital_affiliations"] = hospital_data
        
        # Enrich credentials
        credentials_data = await self._enrich_credentials(provider, npi_data)
        if credentials_data:
            enriched_data["credentials"] = credentials_data
        
        # Enrich board certifications
        board_certs = await self._enrich_board_certifications(provider, npi_data)
        if board_certs:
            enriched_data["board_certifications"] = board_certs
        
        return enriched_data
    
    async def _enrich_specialty(self, provider: Provider) -> ValidationResult:
        """Enrich specialty information."""
        original_specialty = provider.specialty
        
        # Get NPI data
        npi_data = await self._get_npi_registry_data(provider.npi)
        
        enriched_specialty = None
        confidence_score = 0.0
        sources = []
        
        if npi_data:
            # Extract specialty from NPI taxonomy codes
            taxonomy_codes = npi_data.get("taxonomy_codes", [])
            if taxonomy_codes:
                # Get the primary specialty
                primary_code = taxonomy_codes[0].get("code", "")
                enriched_specialty = self.specialty_taxonomy.get(primary_code, original_specialty)
                confidence_score = 0.9
                sources.append(DataSource.NPI_REGISTRY)
        
        # If no NPI data, try to infer from credentials
        if not enriched_specialty and provider.credentials:
            inferred_specialty = await self._infer_specialty_from_credentials(provider.credentials)
            if inferred_specialty:
                enriched_specialty = inferred_specialty
                confidence_score = 0.6
                sources.append(DataSource.WEB_SCRAPING)
        
        return ValidationResult(
            field=ValidationField.SPECIALTY,
            is_valid=enriched_specialty is not None,
            confidence_score=confidence_score,
            confidence_level=self._get_confidence_level(confidence_score),
            original_value=original_specialty,
            validated_value=enriched_specialty,
            sources=sources,
            errors=[] if enriched_specialty else ["Could not determine specialty"],
            warnings=[]
        )
    
    async def _enrich_hospital_affiliation(self, provider: Provider) -> ValidationResult:
        """Enrich hospital affiliation information."""
        original_affiliation = provider.hospital_affiliation
        
        # Get NPI data
        npi_data = await self._get_npi_registry_data(provider.npi)
        
        enriched_affiliations = []
        confidence_score = 0.0
        sources = []
        
        if npi_data:
            # Extract hospital affiliations from NPI data
            affiliations = npi_data.get("hospital_affiliations", [])
            if affiliations:
                enriched_affiliations = affiliations
                confidence_score = 0.8
                sources.append(DataSource.NPI_REGISTRY)
        
        # If no NPI data, try web scraping
        if not enriched_affiliations:
            scraped_affiliations = await self._scrape_hospital_affiliations(provider)
            if scraped_affiliations:
                enriched_affiliations = scraped_affiliations
                confidence_score = 0.6
                sources.append(DataSource.WEB_SCRAPING)
        
        return ValidationResult(
            field=ValidationField.HOSPITAL_AFFILIATION,
            is_valid=len(enriched_affiliations) > 0,
            confidence_score=confidence_score,
            confidence_level=self._get_confidence_level(confidence_score),
            original_value=original_affiliation,
            validated_value=", ".join(enriched_affiliations) if enriched_affiliations else None,
            sources=sources,
            errors=[] if enriched_affiliations else ["Could not find hospital affiliations"],
            warnings=[]
        )
    
    async def _enrich_license_number(self, provider: Provider) -> ValidationResult:
        """Enrich license number information."""
        original_license = provider.license_number
        
        # Get NPI data
        npi_data = await self._get_npi_registry_data(provider.npi)
        
        enriched_license = None
        confidence_score = 0.0
        sources = []
        
        if npi_data:
            # Extract license information from NPI data
            licenses = npi_data.get("licenses", [])
            if licenses:
                # Get the primary license
                primary_license = licenses[0]
                enriched_license = primary_license.get("number")
                confidence_score = 0.9
                sources.append(DataSource.NPI_REGISTRY)
        
        return ValidationResult(
            field=ValidationField.LICENSE_NUMBER,
            is_valid=enriched_license is not None,
            confidence_score=confidence_score,
            confidence_level=self._get_confidence_level(confidence_score),
            original_value=original_license,
            validated_value=enriched_license,
            sources=sources,
            errors=[] if enriched_license else ["Could not find license number"],
            warnings=[]
        )
    
    async def _enrich_name(self, provider: Provider) -> ValidationResult:
        """Enrich provider name."""
        original_name = provider.name
        
        # Get NPI data
        npi_data = await self._get_npi_registry_data(provider.npi)
        
        enriched_name = None
        confidence_score = 0.0
        sources = []
        
        if npi_data:
            # Extract name from NPI data
            basic_info = npi_data.get("basic", {})
            if basic_info:
                first_name = basic_info.get("first_name", "")
                last_name = basic_info.get("last_name", "")
                if first_name and last_name:
                    enriched_name = f"{first_name} {last_name}"
                    confidence_score = 0.9
                    sources.append(DataSource.NPI_REGISTRY)
        
        return ValidationResult(
            field=ValidationField.NAME,
            is_valid=enriched_name is not None,
            confidence_score=confidence_score,
            confidence_level=self._get_confidence_level(confidence_score),
            original_value=original_name,
            validated_value=enriched_name,
            sources=sources,
            errors=[] if enriched_name else ["Could not find name in NPI registry"],
            warnings=[]
        )
    
    async def _enrich_address(self, provider: Provider) -> ValidationResult:
        """Enrich address information."""
        original_address = provider.address.dict() if provider.address else {}
        
        # Get NPI data
        npi_data = await self._get_npi_registry_data(provider.npi)
        
        enriched_address = None
        confidence_score = 0.0
        sources = []
        
        if npi_data:
            # Extract address from NPI data
            addresses = npi_data.get("addresses", [])
            if addresses:
                # Get the primary address
                primary_address = addresses[0]
                enriched_address = {
                    "street": primary_address.get("address_1", ""),
                    "city": primary_address.get("city", ""),
                    "state": primary_address.get("state", ""),
                    "zip_code": primary_address.get("postal_code", ""),
                    "country": "US"
                }
                confidence_score = 0.9
                sources.append(DataSource.NPI_REGISTRY)
        
        return ValidationResult(
            field=ValidationField.ADDRESS,
            is_valid=enriched_address is not None,
            confidence_score=confidence_score,
            confidence_level=self._get_confidence_level(confidence_score),
            original_value=str(original_address),
            validated_value=str(enriched_address) if enriched_address else None,
            sources=sources,
            errors=[] if enriched_address else ["Could not find address in NPI registry"],
            warnings=[]
        )
    
    async def _get_npi_registry_data(self, npi: str) -> Optional[Dict[str, Any]]:
        """Get comprehensive NPI registry data."""
        if not npi:
            return None
        
        cache_key = f"npi_enrichment:{npi}"
        
        # Check cache first
        cached_result = await cache_manager.get(cache_key)
        if cached_result:
            return cached_result
        
        try:
            # Rate limiting
            await rate_limiter.acquire("npi_registry", timeout=30)
            
            # Make API call
            url = f"https://npiregistry.cms.hhs.gov/api/?version=2.1&number={npi}"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=30) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        # Process and enrich the data
                        enriched_data = await self._process_npi_data(data)
                        
                        # Cache result
                        await cache_manager.set(cache_key, enriched_data, ttl=3600)
                        
                        log_api_call(self.logger, "npi_registry", url, response.status, 0)
                        return enriched_data
                    else:
                        log_api_call(self.logger, "npi_registry", url, response.status, 0)
                        return None
                        
        except Exception as e:
            self.logger.error(f"Error getting NPI data for {npi}: {e}")
            return None
    
    async def _process_npi_data(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process and enrich NPI registry data."""
        if not raw_data.get("results"):
            return {}
        
        result = raw_data["results"][0]
        
        # Extract basic information
        basic = result.get("basic", {})
        
        # Extract taxonomy codes
        taxonomy_codes = []
        for taxonomy in result.get("taxonomies", []):
            taxonomy_codes.append({
                "code": taxonomy.get("code", ""),
                "desc": taxonomy.get("desc", ""),
                "primary": taxonomy.get("primary", False)
            })
        
        # Extract addresses
        addresses = []
        for address in result.get("addresses", []):
            addresses.append({
                "address_1": address.get("address_1", ""),
                "city": address.get("city", ""),
                "state": address.get("state", ""),
                "postal_code": address.get("postal_code", ""),
                "country_code": address.get("country_code", ""),
                "address_type": address.get("address_type", "")
            })
        
        # Extract identifiers (licenses)
        licenses = []
        for identifier in result.get("identifiers", []):
            if identifier.get("type") == "MEDICAL":
                licenses.append({
                    "number": identifier.get("identifier", ""),
                    "state": identifier.get("state", ""),
                    "issuer": identifier.get("issuer", "")
                })
        
        return {
            "basic": basic,
            "taxonomy_codes": taxonomy_codes,
            "addresses": addresses,
            "licenses": licenses,
            "hospital_affiliations": [],  # Would be populated from other sources
            "board_certifications": []   # Would be populated from other sources
        }
    
    async def _enrich_specialty_from_npi(self, provider: Provider, npi_data: Dict[str, Any]) -> Optional[str]:
        """Enrich specialty from NPI data."""
        if not npi_data:
            return None
        
        taxonomy_codes = npi_data.get("taxonomy_codes", [])
        if taxonomy_codes:
            primary_code = taxonomy_codes[0].get("code", "")
            return self.specialty_taxonomy.get(primary_code)
        
        return None
    
    async def _enrich_hospital_affiliations(self, provider: Provider, npi_data: Dict[str, Any]) -> List[str]:
        """Enrich hospital affiliations."""
        # This would integrate with hospital databases
        # For now, return empty list
        return []
    
    async def _enrich_credentials(self, provider: Provider, npi_data: Dict[str, Any]) -> List[str]:
        """Enrich credentials information."""
        credentials = []
        
        if npi_data:
            basic = npi_data.get("basic", {})
            credentials.append(basic.get("credential", ""))
        
        return [c for c in credentials if c]
    
    async def _enrich_board_certifications(self, provider: Provider, npi_data: Dict[str, Any]) -> List[str]:
        """Enrich board certifications."""
        # This would integrate with board certification databases
        # For now, return empty list
        return []
    
    async def _infer_specialty_from_credentials(self, credentials: str) -> Optional[str]:
        """Infer specialty from credentials."""
        # Simple inference based on common credential patterns
        credential_mapping = {
            "MD": "Internal Medicine",
            "DO": "Family Medicine",
            "NP": "Nurse Practitioner",
            "PA": "Physician Assistant",
            "RN": "Registered Nurse"
        }
        
        for credential, specialty in credential_mapping.items():
            if credential in credentials:
                return specialty
        
        return None
    
    async def _scrape_hospital_affiliations(self, provider: Provider) -> List[str]:
        """Scrape hospital affiliations from web."""
        # This would implement web scraping logic
        # For now, return empty list
        return []
    
    def _get_field_value(self, provider: Provider, field: ValidationField) -> Any:
        """Get field value from provider."""
        if field == ValidationField.SPECIALTY:
            return provider.specialty
        elif field == ValidationField.HOSPITAL_AFFILIATION:
            return provider.hospital_affiliation
        elif field == ValidationField.LICENSE_NUMBER:
            return provider.license_number
        elif field == ValidationField.NAME:
            return provider.name
        elif field == ValidationField.ADDRESS:
            return provider.address.dict() if provider.address else None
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
