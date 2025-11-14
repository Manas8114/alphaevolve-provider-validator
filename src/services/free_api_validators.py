"""
Free API Validators - 100% FOSS Alternatives to Paid APIs
"""

import re
import asyncio
from typing import Dict, Any, Optional, Tuple
from datetime import datetime
import dns.resolver

try:
    from geopy.geocoders import Nominatim
    from geopy.exc import GeocoderTimedOut, GeocoderServiceError
    GEOPY_AVAILABLE = True
except ImportError:
    GEOPY_AVAILABLE = False
    print("Warning: geopy not available. Install with: pip install geopy")

try:
    import phonenumbers
    from phonenumbers import NumberParseException
    PHONENUMBERS_AVAILABLE = True
except ImportError:
    PHONENUMBERS_AVAILABLE = False
    print("Warning: phonenumbers not available. Install with: pip install phonenumbers")

try:
    from email_validator import validate_email, EmailNotValidError
    EMAIL_VALIDATOR_AVAILABLE = True
except ImportError:
    EMAIL_VALIDATOR_AVAILABLE = False
    print("Warning: email-validator not available. Install with: pip install email-validator")

from ..utils.logger import get_logger


class FreeAPIValidators:
    """
    Free API Validators - No API Keys Required
    
    Features:
    - Geocoding via OpenStreetMap Nominatim (free)
    - Phone validation via libphonenumber (free, offline)
    - Email validation via DNS + regex (free, offline)
    - Address normalization (free)
    - 100% open source
    """
    
    def __init__(self, user_agent: str = "AlphaEvolveHealthcare/2.0"):
        self.logger = get_logger("free_api_validators")
        self.user_agent = user_agent
        
        # Initialize geocoder
        if GEOPY_AVAILABLE:
            self.geocoder = Nominatim(user_agent=self.user_agent)
            self.logger.info("Geocoder initialized (OpenStreetMap Nominatim)")
        else:
            self.geocoder = None
            self.logger.warning("Geocoding not available")
        
        self.logger.info("Free API Validators initialized (100% FOSS)")
    
    async def validate_phone(self, phone: str, country_code: str = "US") -> Dict[str, Any]:
        """
        Validate phone number using libphonenumber (free, offline).
        
        Args:
            phone: Phone number to validate
            country_code: ISO country code (default: US)
            
        Returns:
            Validation result
        """
        if not PHONENUMBERS_AVAILABLE:
            return self._fallback_phone_validation(phone)
        
        try:
            # Parse phone number
            parsed = phonenumbers.parse(phone, country_code)
            
            # Validate
            is_valid = phonenumbers.is_valid_number(parsed)
            is_possible = phonenumbers.is_possible_number(parsed)
            
            # Get number type
            number_type = phonenumbers.number_type(parsed)
            type_name = {
                0: "FIXED_LINE",
                1: "MOBILE",
                2: "FIXED_LINE_OR_MOBILE",
                3: "TOLL_FREE",
                4: "PREMIUM_RATE",
                5: "SHARED_COST",
                6: "VOIP",
                7: "PERSONAL_NUMBER",
                8: "PAGER",
                9: "UAN",
                10: "VOICEMAIL",
                99: "UNKNOWN"
            }.get(number_type, "UNKNOWN")
            
            # Format number
            formatted_national = phonenumbers.format_number(
                parsed, phonenumbers.PhoneNumberFormat.NATIONAL
            )
            formatted_international = phonenumbers.format_number(
                parsed, phonenumbers.PhoneNumberFormat.INTERNATIONAL
            )
            formatted_e164 = phonenumbers.format_number(
                parsed, phonenumbers.PhoneNumberFormat.E164
            )
            
            # Get carrier (if available)
            try:
                from phonenumbers import carrier
                carrier_name = carrier.name_for_number(parsed, "en")
            except:
                carrier_name = None
            
            return {
                "is_valid": is_valid,
                "is_possible": is_possible,
                "original": phone,
                "formatted_national": formatted_national,
                "formatted_international": formatted_international,
                "formatted_e164": formatted_e164,
                "country_code": parsed.country_code,
                "national_number": parsed.national_number,
                "number_type": type_name,
                "carrier": carrier_name,
                "confidence_score": 0.95 if is_valid else 0.3,
                "source": "libphonenumber (free)",
                "timestamp": datetime.utcnow().isoformat()
            }
        except NumberParseException as e:
            self.logger.warning(f"Phone parse error: {e}")
            return {
                "is_valid": False,
                "error": str(e),
                "original": phone,
                "confidence_score": 0.0,
                "source": "libphonenumber (free)"
            }
        except Exception as e:
            self.logger.error(f"Phone validation error: {e}")
            return self._fallback_phone_validation(phone)
    
    async def validate_email(self, email: str) -> Dict[str, Any]:
        """
        Validate email using DNS MX records and regex (free, offline).
        
        Args:
            email: Email address to validate
            
        Returns:
            Validation result
        """
        if not EMAIL_VALIDATOR_AVAILABLE:
            return self._fallback_email_validation(email)
        
        try:
            # Validate email
            validation = validate_email(email, check_deliverability=True)
            
            # Extract domain
            domain = email.split('@')[1] if '@' in email else None
            
            # Check MX records
            mx_records = []
            has_mx = False
            if domain:
                try:
                    mx_records = dns.resolver.resolve(domain, 'MX')
                    has_mx = len(mx_records) > 0
                except:
                    has_mx = False
            
            return {
                "is_valid": True,
                "original": email,
                "normalized": validation.normalized,
                "domain": domain,
                "has_mx_records": has_mx,
                "mx_count": len(mx_records),
                "confidence_score": 0.9 if has_mx else 0.7,
                "source": "email-validator + DNS (free)",
                "timestamp": datetime.utcnow().isoformat()
            }
        except EmailNotValidError as e:
            return {
                "is_valid": False,
                "error": str(e),
                "original": email,
                "confidence_score": 0.0,
                "source": "email-validator (free)"
            }
        except Exception as e:
            self.logger.error(f"Email validation error: {e}")
            return self._fallback_email_validation(email)
    
    async def geocode_address(self, address: str) -> Dict[str, Any]:
        """
        Geocode address using OpenStreetMap Nominatim (free).
        
        Args:
            address: Address to geocode
            
        Returns:
            Geocoding result
        """
        if not GEOPY_AVAILABLE or not self.geocoder:
            return self._fallback_geocoding(address)
        
        try:
            # Geocode with timeout
            location = await asyncio.to_thread(
                self.geocoder.geocode,
                address,
                timeout=10
            )
            
            if not location:
                return {
                    "success": False,
                    "error": "Address not found",
                    "original": address,
                    "confidence_score": 0.0,
                    "source": "OSM Nominatim (free)"
                }
            
            return {
                "success": True,
                "original": address,
                "formatted_address": location.address,
                "latitude": location.latitude,
                "longitude": location.longitude,
                "raw_data": location.raw,
                "confidence_score": 0.85,
                "source": "OSM Nominatim (free)",
                "timestamp": datetime.utcnow().isoformat()
            }
        except (GeocoderTimedOut, GeocoderServiceError) as e:
            self.logger.warning(f"Geocoding error: {e}")
            return {
                "success": False,
                "error": str(e),
                "original": address,
                "confidence_score": 0.0,
                "source": "OSM Nominatim (free)"
            }
        except Exception as e:
            self.logger.error(f"Geocoding exception: {e}")
            return self._fallback_geocoding(address)
    
    async def reverse_geocode(self, latitude: float, longitude: float) -> Dict[str, Any]:
        """
        Reverse geocode coordinates using OSM Nominatim (free).
        
        Args:
            latitude: Latitude
            longitude: Longitude
            
        Returns:
            Reverse geocoding result
        """
        if not GEOPY_AVAILABLE or not self.geocoder:
            return {"success": False, "error": "Geocoding not available"}
        
        try:
            location = await asyncio.to_thread(
                self.geocoder.reverse,
                f"{latitude}, {longitude}",
                timeout=10
            )
            
            if not location:
                return {
                    "success": False,
                    "error": "Location not found",
                    "coordinates": {"lat": latitude, "lon": longitude}
                }
            
            return {
                "success": True,
                "coordinates": {"lat": latitude, "lon": longitude},
                "address": location.address,
                "raw_data": location.raw,
                "source": "OSM Nominatim (free)"
            }
        except Exception as e:
            self.logger.error(f"Reverse geocoding error: {e}")
            return {"success": False, "error": str(e)}
    
    async def normalize_address(self, address: str) -> Dict[str, Any]:
        """
        Normalize and standardize address.
        
        Args:
            address: Address to normalize
            
        Returns:
            Normalized address
        """
        # Geocode to get normalized form
        geo_result = await self.geocode_address(address)
        
        if geo_result.get("success"):
            return {
                "success": True,
                "original": address,
                "normalized": geo_result.get("formatted_address"),
                "components": self._parse_address_components(geo_result.get("raw_data", {})),
                "confidence_score": 0.8,
                "source": "OSM Nominatim (free)"
            }
        
        # Fallback: basic normalization
        return self._fallback_address_normalization(address)
    
    def _parse_address_components(self, raw_data: Dict[str, Any]) -> Dict[str, str]:
        """Parse address components from OSM raw data."""
        address_data = raw_data.get("address", {})
        
        return {
            "street": address_data.get("road", ""),
            "house_number": address_data.get("house_number", ""),
            "city": address_data.get("city") or address_data.get("town") or address_data.get("village", ""),
            "state": address_data.get("state", ""),
            "postal_code": address_data.get("postcode", ""),
            "country": address_data.get("country", ""),
            "country_code": address_data.get("country_code", "").upper()
        }
    
    def _fallback_phone_validation(self, phone: str) -> Dict[str, Any]:
        """Fallback phone validation using regex."""
        # Simple regex for US phone numbers
        us_pattern = re.compile(r'^\(?([0-9]{3})\)?[-. ]?([0-9]{3})[-. ]?([0-9]{4})$')
        match = us_pattern.match(phone.strip())
        
        if match:
            formatted = f"({match.group(1)}) {match.group(2)}-{match.group(3)}"
            return {
                "is_valid": True,
                "original": phone,
                "formatted_national": formatted,
                "confidence_score": 0.6,
                "source": "regex fallback"
            }
        
        return {
            "is_valid": False,
            "original": phone,
            "confidence_score": 0.0,
            "source": "regex fallback"
        }
    
    def _fallback_email_validation(self, email: str) -> Dict[str, Any]:
        """Fallback email validation using regex."""
        email_pattern = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
        is_valid = email_pattern.match(email.strip()) is not None
        
        return {
            "is_valid": is_valid,
            "original": email,
            "confidence_score": 0.5 if is_valid else 0.0,
            "source": "regex fallback"
        }
    
    def _fallback_geocoding(self, address: str) -> Dict[str, Any]:
        """Fallback geocoding (returns original address)."""
        return {
            "success": False,
            "error": "Geocoding service not available",
            "original": address,
            "confidence_score": 0.0,
            "source": "fallback"
        }
    
    def _fallback_address_normalization(self, address: str) -> Dict[str, Any]:
        """Fallback address normalization."""
        # Basic cleanup
        normalized = ' '.join(address.strip().split())
        normalized = normalized.title()  # Title case
        
        # Try to extract components with regex
        components = {}
        
        # Extract zip code
        zip_match = re.search(r'\b\d{5}(?:-\d{4})?\b', normalized)
        if zip_match:
            components["postal_code"] = zip_match.group()
        
        # Extract state (2-letter code)
        state_match = re.search(r'\b[A-Z]{2}\b', normalized.upper())
        if state_match:
            components["state"] = state_match.group()
        
        return {
            "success": True,
            "original": address,
            "normalized": normalized,
            "components": components,
            "confidence_score": 0.4,
            "source": "regex fallback"
        }
    
    def get_status(self) -> Dict[str, Any]:
        """Get validator status."""
        return {
            "geocoding_available": GEOPY_AVAILABLE and self.geocoder is not None,
            "phone_validation_available": PHONENUMBERS_AVAILABLE,
            "email_validation_available": EMAIL_VALIDATOR_AVAILABLE,
            "all_free": True,
            "no_api_keys_required": True
        }


# Singleton instance
_validators_instance: Optional[FreeAPIValidators] = None


def get_free_validators() -> FreeAPIValidators:
    """Get or create validators singleton."""
    global _validators_instance
    if _validators_instance is None:
        _validators_instance = FreeAPIValidators()
    return _validators_instance


