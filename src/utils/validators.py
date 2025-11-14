"""
Data validation utilities for healthcare provider information.
"""

import re
import phonenumbers
from typing import Optional, Tuple, Dict, Any
from urllib.parse import urlparse

from ..core.enums import ValidationField
from ..utils.logger import get_logger


class DataValidators:
    """
    Collection of data validation utilities.
    """
    
    def __init__(self):
        self.logger = get_logger("validators")
    
    def validate_npi(self, npi: str) -> Tuple[bool, str]:
        """
        Validate NPI (National Provider Identifier).
        
        Args:
            npi: NPI string to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not npi:
            return False, "NPI is required"
        
        # Remove any non-digit characters
        clean_npi = re.sub(r'\D', '', npi)
        
        if len(clean_npi) != 10:
            return False, "NPI must be exactly 10 digits"
        
        if not clean_npi.isdigit():
            return False, "NPI must contain only digits"
        
        # Luhn algorithm validation
        if not self._luhn_check(clean_npi):
            return False, "Invalid NPI checksum"
        
        return True, ""
    
    def validate_phone(self, phone: str) -> Tuple[bool, str, Optional[str]]:
        """
        Validate and normalize phone number.
        
        Args:
            phone: Phone number string
            
        Returns:
            Tuple of (is_valid, error_message, normalized_phone)
        """
        if not phone:
            return False, "Phone number is required", None
        
        try:
            # Parse phone number
            parsed = phonenumbers.parse(phone, "US")
            
            # Check if valid
            if not phonenumbers.is_valid_number(parsed):
                return False, "Invalid phone number format", None
            
            # Normalize to E.164 format
            normalized = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
            
            return True, "", normalized
            
        except phonenumbers.NumberParseException as e:
            return False, f"Phone number parsing error: {str(e)}", None
    
    def validate_email(self, email: str) -> Tuple[bool, str]:
        """
        Validate email address.
        
        Args:
            email: Email string to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not email:
            return False, "Email is required"
        
        # Basic email regex
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        
        if not re.match(email_pattern, email):
            return False, "Invalid email format"
        
        return True, ""
    
    def validate_website(self, website: str) -> Tuple[bool, str, Optional[str]]:
        """
        Validate and normalize website URL.
        
        Args:
            website: Website URL string
            
        Returns:
            Tuple of (is_valid, error_message, normalized_url)
        """
        if not website:
            return False, "Website URL is required", None
        
        # Add protocol if missing
        if not website.startswith(('http://', 'https://')):
            website = 'https://' + website
        
        try:
            parsed = urlparse(website)
            
            if not parsed.netloc:
                return False, "Invalid website URL", None
            
            # Normalize URL
            normalized = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
            if parsed.query:
                normalized += f"?{parsed.query}"
            if parsed.fragment:
                normalized += f"#{parsed.fragment}"
            
            return True, "", normalized
            
        except Exception as e:
            return False, f"URL parsing error: {str(e)}", None
    
    def validate_address(self, address: Dict[str, str]) -> Tuple[bool, str, Dict[str, str]]:
        """
        Validate address components.
        
        Args:
            address: Address dictionary with street, city, state, zip_code
            
        Returns:
            Tuple of (is_valid, error_message, normalized_address)
        """
        errors = []
        normalized = {}
        
        # Validate required fields
        if not address.get('street'):
            errors.append("Street address is required")
        else:
            normalized['street'] = address['street'].strip()
        
        if not address.get('city'):
            errors.append("City is required")
        else:
            normalized['city'] = address['city'].strip().title()
        
        if not address.get('state'):
            errors.append("State is required")
        else:
            state = address['state'].strip().upper()
            if len(state) == 2:
                normalized['state'] = state
            else:
                # Convert full state name to abbreviation
                state_abbrev = self._get_state_abbreviation(state)
                if state_abbrev:
                    normalized['state'] = state_abbrev
                else:
                    errors.append("Invalid state")
        
        if not address.get('zip_code'):
            errors.append("ZIP code is required")
        else:
            zip_code = re.sub(r'\D', '', address['zip_code'])
            if len(zip_code) == 5:
                normalized['zip_code'] = zip_code
            elif len(zip_code) == 9:
                normalized['zip_code'] = f"{zip_code[:5]}-{zip_code[5:]}"
            else:
                errors.append("Invalid ZIP code format")
        
        normalized['country'] = address.get('country', 'US')
        
        is_valid = len(errors) == 0
        error_message = "; ".join(errors) if errors else ""
        
        return is_valid, error_message, normalized
    
    def validate_license_number(self, license: str, state: str) -> Tuple[bool, str]:
        """
        Validate medical license number.
        
        Args:
            license: License number string
            state: State abbreviation
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not license:
            return False, "License number is required"
        
        # Basic format validation (varies by state)
        if len(license) < 3 or len(license) > 20:
            return False, "Invalid license number length"
        
        # Check for valid characters (alphanumeric and some special chars)
        if not re.match(r'^[A-Za-z0-9\-\.]+$', license):
            return False, "License number contains invalid characters"
        
        return True, ""
    
    def _luhn_check(self, number: str) -> bool:
        """
        Validate number using Luhn algorithm.
        
        Args:
            number: Number string to validate
            
        Returns:
            True if valid
        """
        def luhn_checksum(card_num):
            def digits_of(n):
                return [int(d) for d in str(n)]
            digits = digits_of(card_num)
            odd_digits = digits[-1::-2]
            even_digits = digits[-2::-2]
            checksum = sum(odd_digits)
            for d in even_digits:
                checksum += sum(digits_of(d*2))
            return checksum % 10
        
        return luhn_checksum(number) == 0
    
    def _get_state_abbreviation(self, state_name: str) -> Optional[str]:
        """
        Convert full state name to abbreviation.
        
        Args:
            state_name: Full state name
            
        Returns:
            State abbreviation or None
        """
        state_mapping = {
            'alabama': 'AL', 'alaska': 'AK', 'arizona': 'AZ', 'arkansas': 'AR',
            'california': 'CA', 'colorado': 'CO', 'connecticut': 'CT', 'delaware': 'DE',
            'florida': 'FL', 'georgia': 'GA', 'hawaii': 'HI', 'idaho': 'ID',
            'illinois': 'IL', 'indiana': 'IN', 'iowa': 'IA', 'kansas': 'KS',
            'kentucky': 'KY', 'louisiana': 'LA', 'maine': 'ME', 'maryland': 'MD',
            'massachusetts': 'MA', 'michigan': 'MI', 'minnesota': 'MN', 'mississippi': 'MS',
            'missouri': 'MO', 'montana': 'MT', 'nebraska': 'NE', 'nevada': 'NV',
            'new hampshire': 'NH', 'new jersey': 'NJ', 'new mexico': 'NM', 'new york': 'NY',
            'north carolina': 'NC', 'north dakota': 'ND', 'ohio': 'OH', 'oklahoma': 'OK',
            'oregon': 'OR', 'pennsylvania': 'PA', 'rhode island': 'RI', 'south carolina': 'SC',
            'south dakota': 'SD', 'tennessee': 'TN', 'texas': 'TX', 'utah': 'UT',
            'vermont': 'VT', 'virginia': 'VA', 'washington': 'WA', 'west virginia': 'WV',
            'wisconsin': 'WI', 'wyoming': 'WY'
        }
        
        return state_mapping.get(state_name.lower())
    
    def validate_provider_name(self, name: str) -> Tuple[bool, str, str]:
        """
        Validate and normalize provider name.
        
        Args:
            name: Provider name string
            
        Returns:
            Tuple of (is_valid, error_message, normalized_name)
        """
        if not name:
            return False, "Provider name is required", ""
        
        # Remove extra whitespace and normalize
        normalized = ' '.join(name.split())
        
        # Check for minimum length
        if len(normalized) < 2:
            return False, "Provider name too short", ""
        
        # Check for valid characters (letters, spaces, hyphens, apostrophes)
        if not re.match(r"^[a-zA-Z\s\-']+$", normalized):
            return False, "Provider name contains invalid characters", ""
        
        return True, "", normalized
    
    def get_validation_summary(self, provider_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get validation summary for all provider fields.
        
        Args:
            provider_data: Provider data dictionary
            
        Returns:
            Validation summary
        """
        summary = {
            "total_fields": 0,
            "valid_fields": 0,
            "invalid_fields": 0,
            "field_results": {}
        }
        
        # Validate each field
        validations = [
            ("name", self.validate_provider_name),
            ("npi", lambda x: self.validate_npi(x) + (None,)),
            ("phone", self.validate_phone),
            ("email", lambda x: self.validate_email(x) + (None,)),
            ("website", self.validate_website)
        ]
        
        for field, validator in validations:
            if field in provider_data:
                summary["total_fields"] += 1
                result = validator(provider_data[field])
                
                if result[0]:  # is_valid
                    summary["valid_fields"] += 1
                    summary["field_results"][field] = {"valid": True, "message": ""}
                else:
                    summary["invalid_fields"] += 1
                    summary["field_results"][field] = {"valid": False, "message": result[1]}
        
        return summary
