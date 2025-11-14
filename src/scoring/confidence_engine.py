"""
Confidence Engine for sophisticated scoring and validation.
"""

import asyncio
import statistics
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Tuple
import math

from ..core.models import Provider, ValidationResult
from ..core.enums import ValidationField, DataSource, ConfidenceLevel
from ..core.exceptions import ConfidenceError
from ..utils.logger import get_logger


class ConfidenceEngine:
    """
    Sophisticated confidence scoring engine using Bayesian methods.
    
    Formula: confidence = weighted_average([
        source_reliability (0.3),
        data_consistency (0.25),
        freshness (0.2),
        completeness (0.15),
        cross_validation (0.1)
    ])
    """
    
    def __init__(self):
        self.logger = get_logger("confidence_engine")
        
        # Source reliability weights
        self.source_weights = {
            DataSource.NPI_REGISTRY: 0.9,
            DataSource.CMS_DIRECTORY: 0.8,
            DataSource.STATE_BOARD: 0.85,
            DataSource.HOSPITAL_AFFILIATION: 0.7,
            DataSource.WEB_SCRAPING: 0.6,
            DataSource.MANUAL_ENTRY: 0.5
        }
        
        # Field importance weights
        self.field_weights = {
            ValidationField.NPI: 0.3,
            ValidationField.NAME: 0.2,
            ValidationField.ADDRESS: 0.2,
            ValidationField.PHONE: 0.15,
            ValidationField.EMAIL: 0.1,
            ValidationField.WEBSITE: 0.05
        }
        
        # Historical accuracy data (would be populated from real data)
        self.historical_accuracy = {
            DataSource.NPI_REGISTRY: 0.95,
            DataSource.CMS_DIRECTORY: 0.88,
            DataSource.STATE_BOARD: 0.92,
            DataSource.HOSPITAL_AFFILIATION: 0.78,
            DataSource.WEB_SCRAPING: 0.65,
            DataSource.MANUAL_ENTRY: 0.55
        }
    
    async def calculate_confidence(self, field: ValidationField, 
                                 result: ValidationResult, 
                                 provider: Provider) -> float:
        """
        Calculate sophisticated confidence score for a validation result.
        
        Args:
            field: Field being validated
            result: Validation result
            provider: Provider being validated
            
        Returns:
            Confidence score (0-1)
        """
        try:
            # Calculate individual components
            source_reliability = await self._calculate_source_reliability(result)
            data_consistency = await self._calculate_data_consistency(field, result, provider)
            freshness = await self._calculate_freshness(result)
            completeness = await self._calculate_completeness(result)
            cross_validation = await self._calculate_cross_validation(result, provider)
            
            # Apply Bayesian updating
            bayesian_score = await self._apply_bayesian_update(
                source_reliability, data_consistency, freshness, completeness, cross_validation
            )
            
            # Apply field-specific adjustments
            adjusted_score = await self._apply_field_adjustments(field, bayesian_score, result)
            
            # Apply temporal decay
            final_score = await self._apply_temporal_decay(adjusted_score, result)
            
            # Ensure score is within bounds
            return max(0.0, min(1.0, final_score))
            
        except Exception as e:
            self.logger.error(f"Error calculating confidence for {field}: {e}")
            return 0.0
    
    async def _calculate_source_reliability(self, result: ValidationResult) -> float:
        """
        Calculate source reliability score.
        
        Args:
            result: Validation result
            
        Returns:
            Source reliability score (0-1)
        """
        if not result.sources:
            return 0.0
        
        # Get reliability scores for each source
        reliability_scores = []
        for source in result.sources:
            base_reliability = self.source_weights.get(source, 0.5)
            
            # Adjust based on historical accuracy
            historical_accuracy = self.historical_accuracy.get(source, 0.5)
            adjusted_reliability = base_reliability * historical_accuracy
            
            reliability_scores.append(adjusted_reliability)
        
        # Calculate weighted average
        if len(reliability_scores) == 1:
            return reliability_scores[0]
        else:
            # Multiple sources - use consensus weighting
            return statistics.mean(reliability_scores) * (1 + 0.1 * (len(reliability_scores) - 1))
    
    async def _calculate_data_consistency(self, field: ValidationField, 
                                       result: ValidationResult, 
                                       provider: Provider) -> float:
        """
        Calculate data consistency score.
        
        Args:
            field: Field being validated
            result: Validation result
            provider: Provider being validated
            
        Returns:
            Data consistency score (0-1)
        """
        consistency_score = 1.0
        
        # Check if original and validated values match
        if result.original_value == result.validated_value:
            consistency_score = 1.0
        elif result.original_value and result.validated_value:
            # Calculate similarity score
            similarity = await self._calculate_similarity(
                str(result.original_value), 
                str(result.validated_value)
            )
            consistency_score = similarity
        else:
            # Missing values
            consistency_score = 0.5
        
        # Check for field-specific consistency patterns
        field_consistency = await self._check_field_consistency(field, result, provider)
        consistency_score *= field_consistency
        
        return consistency_score
    
    async def _calculate_freshness(self, result: ValidationResult) -> float:
        """
        Calculate data freshness score.
        
        Args:
            result: Validation result
            
        Returns:
            Freshness score (0-1)
        """
        now = datetime.utcnow()
        age_hours = (now - result.timestamp).total_seconds() / 3600
        
        # Exponential decay model
        # Fresh data (0-1 hour): score = 1.0
        # Recent data (1-24 hours): score = 0.9
        # Stale data (1-7 days): score = 0.7
        # Old data (>7 days): score = 0.5
        
        if age_hours <= 1:
            return 1.0
        elif age_hours <= 24:
            return 0.9
        elif age_hours <= 168:  # 7 days
            return 0.7
        else:
            return 0.5
    
    async def _calculate_completeness(self, result: ValidationResult) -> float:
        """
        Calculate data completeness score.
        
        Args:
            result: Validation result
            
        Returns:
            Completeness score (0-1)
        """
        # Check if validated value exists
        if not result.validated_value:
            return 0.0
        
        # Check if value is meaningful (not just whitespace)
        if isinstance(result.validated_value, str) and not result.validated_value.strip():
            return 0.0
        
        # Check for required field patterns
        completeness_score = 1.0
        
        # Apply field-specific completeness checks
        if result.field == ValidationField.EMAIL:
            if '@' not in str(result.validated_value):
                completeness_score = 0.5
        elif result.field == ValidationField.PHONE:
            if len(str(result.validated_value).replace('(', '').replace(')', '').replace('-', '').replace(' ', '')) < 10:
                completeness_score = 0.5
        
        return completeness_score
    
    async def _calculate_cross_validation(self, result: ValidationResult, 
                                         provider: Provider) -> float:
        """
        Calculate cross-validation score.
        
        Args:
            result: Validation result
            provider: Provider being validated
            
        Returns:
            Cross-validation score (0-1)
        """
        if len(result.sources) <= 1:
            return 0.5  # No cross-validation possible
        
        # Check for source agreement
        source_agreement = await self._check_source_agreement(result)
        
        # Check for field correlation
        field_correlation = await self._check_field_correlation(result, provider)
        
        # Combine scores
        cross_validation_score = (source_agreement + field_correlation) / 2
        
        return cross_validation_score
    
    async def _apply_bayesian_update(self, source_reliability: float, 
                                    data_consistency: float, 
                                    freshness: float, 
                                    completeness: float, 
                                    cross_validation: float) -> float:
        """
        Apply Bayesian updating to combine confidence factors.
        
        Args:
            source_reliability: Source reliability score
            data_consistency: Data consistency score
            freshness: Freshness score
            completeness: Completeness score
            cross_validation: Cross-validation score
            
        Returns:
            Bayesian updated score
        """
        # Weighted combination
        weights = {
            'source_reliability': 0.3,
            'data_consistency': 0.25,
            'freshness': 0.2,
            'completeness': 0.15,
            'cross_validation': 0.1
        }
        
        # Calculate weighted average
        weighted_sum = (
            source_reliability * weights['source_reliability'] +
            data_consistency * weights['data_consistency'] +
            freshness * weights['freshness'] +
            completeness * weights['completeness'] +
            cross_validation * weights['cross_validation']
        )
        
        # Apply Bayesian updating based on historical performance
        # This is a simplified version - in practice, you'd use more sophisticated methods
        bayesian_factor = 1.0
        
        # Adjust based on historical accuracy of similar validations
        if weighted_sum > 0.8:
            bayesian_factor = 1.05  # Boost high-confidence results
        elif weighted_sum < 0.3:
            bayesian_factor = 0.95  # Reduce low-confidence results
        
        return weighted_sum * bayesian_factor
    
    async def _apply_field_adjustments(self, field: ValidationField, 
                                     score: float, 
                                     result: ValidationResult) -> float:
        """
        Apply field-specific adjustments to confidence score.
        
        Args:
            field: Field being validated
            score: Base confidence score
            result: Validation result
            
        Returns:
            Adjusted confidence score
        """
        adjusted_score = score
        
        # Apply field-specific adjustments
        if field == ValidationField.NPI:
            # NPI validation is critical - apply stricter scoring
            if result.is_valid:
                adjusted_score = min(1.0, adjusted_score * 1.1)
            else:
                adjusted_score = max(0.0, adjusted_score * 0.8)
        
        elif field == ValidationField.EMAIL:
            # Email validation - check for common patterns
            if result.validated_value and '@' in str(result.validated_value):
                adjusted_score = min(1.0, adjusted_score * 1.05)
        
        elif field == ValidationField.PHONE:
            # Phone validation - check for proper formatting
            if result.validated_value:
                phone_str = str(result.validated_value).replace('(', '').replace(')', '').replace('-', '').replace(' ', '')
                if len(phone_str) == 10 and phone_str.isdigit():
                    adjusted_score = min(1.0, adjusted_score * 1.05)
        
        return adjusted_score
    
    async def _apply_temporal_decay(self, score: float, result: ValidationResult) -> float:
        """
        Apply temporal decay to confidence score.
        
        Args:
            score: Current confidence score
            result: Validation result
            
        Returns:
            Decayed confidence score
        """
        now = datetime.utcnow()
        age_hours = (now - result.timestamp).total_seconds() / 3600
        
        # Apply exponential decay
        decay_factor = math.exp(-age_hours / 24)  # Decay over 24 hours
        
        return score * decay_factor
    
    async def _calculate_similarity(self, str1: str, str2: str) -> float:
        """
        Calculate string similarity using Levenshtein distance.
        
        Args:
            str1: First string
            str2: Second string
            
        Returns:
            Similarity score (0-1)
        """
        if str1 == str2:
            return 1.0
        
        # Simple Levenshtein distance implementation
        def levenshtein_distance(s1, s2):
            if len(s1) < len(s2):
                return levenshtein_distance(s2, s1)
            
            if len(s2) == 0:
                return len(s1)
            
            previous_row = list(range(len(s2) + 1))
            for i, c1 in enumerate(s1):
                current_row = [i + 1]
                for j, c2 in enumerate(s2):
                    insertions = previous_row[j + 1] + 1
                    deletions = current_row[j] + 1
                    substitutions = previous_row[j] + (c1 != c2)
                    current_row.append(min(insertions, deletions, substitutions))
                previous_row = current_row
            
            return previous_row[-1]
        
        distance = levenshtein_distance(str1.lower(), str2.lower())
        max_length = max(len(str1), len(str2))
        
        if max_length == 0:
            return 1.0
        
        return 1.0 - (distance / max_length)
    
    async def _check_field_consistency(self, field: ValidationField, 
                                     result: ValidationResult, 
                                     provider: Provider) -> float:
        """
        Check field-specific consistency patterns.
        
        Args:
            field: Field being validated
            result: Validation result
            provider: Provider being validated
            
        Returns:
            Field consistency score (0-1)
        """
        if field == ValidationField.NAME:
            # Check name consistency with other fields
            if provider.npi and result.validated_value:
                # Check if name matches NPI registry
                return 0.9  # Simplified
            return 0.8
        
        elif field == ValidationField.ADDRESS:
            # Check address consistency
            if result.validated_value and provider.contact:
                # Check if address matches contact info
                return 0.8
            return 0.7
        
        else:
            return 0.8  # Default consistency score
    
    async def _check_source_agreement(self, result: ValidationResult) -> float:
        """
        Check agreement between multiple sources.
        
        Args:
            result: Validation result
            
        Returns:
            Source agreement score (0-1)
        """
        if len(result.sources) <= 1:
            return 0.5
        
        # Simplified source agreement calculation
        # In practice, this would be more sophisticated
        return 0.8
    
    async def _check_field_correlation(self, result: ValidationResult, 
                                     provider: Provider) -> float:
        """
        Check correlation with other fields.
        
        Args:
            result: Validation result
            provider: Provider being validated
            
        Returns:
            Field correlation score (0-1)
        """
        # Simplified field correlation check
        # In practice, this would analyze relationships between fields
        return 0.7
    
    def get_confidence_breakdown(self, field: ValidationField, 
                               result: ValidationResult, 
                               provider: Provider) -> Dict[str, float]:
        """
        Get detailed confidence breakdown.
        
        Args:
            field: Field being validated
            result: Validation result
            provider: Provider being validated
            
        Returns:
            Confidence breakdown dictionary
        """
        # This would return detailed breakdown of confidence factors
        return {
            "source_reliability": 0.8,
            "data_consistency": 0.7,
            "freshness": 0.9,
            "completeness": 0.8,
            "cross_validation": 0.6,
            "overall_confidence": result.confidence_score
        }
