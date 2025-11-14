"""
Consensus Builder for multi-source validation and agreement analysis.
"""

import statistics
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import asyncio

from ..core.models import Provider, ValidationResult
from ..core.enums import ValidationField, DataSource, ConfidenceLevel
from ..utils.logger import get_logger


class ConsensusBuilder:
    """
    Consensus Builder for multi-source validation and agreement analysis.
    
    Features:
    - Multi-source consensus calculation
    - Source reliability weighting
    - Conflict resolution
    - Agreement scoring
    - Consensus confidence calculation
    """
    
    def __init__(self):
        self.logger = get_logger("consensus_builder")
        
        # Source reliability weights
        self.source_weights = {
            DataSource.NPI_REGISTRY: 0.9,
            DataSource.CMS_DIRECTORY: 0.8,
            DataSource.STATE_BOARD: 0.85,
            DataSource.HOSPITAL_AFFILIATION: 0.7,
            DataSource.WEB_SCRAPING: 0.6,
            DataSource.MANUAL_ENTRY: 0.5
        }
        
        # Consensus thresholds
        self.consensus_threshold = 0.7
        self.agreement_threshold = 0.8
        self.conflict_threshold = 0.3
    
    async def build_consensus(self, validation_results: List[ValidationResult]) -> Dict[str, Any]:
        """
        Build consensus from multiple validation results.
        
        Args:
            validation_results: List of validation results
            
        Returns:
            Consensus result dictionary
        """
        if not validation_results:
            return {
                "consensus_value": None,
                "consensus_confidence": 0.0,
                "agreement_score": 0.0,
                "conflict_score": 0.0,
                "source_agreement": {},
                "recommendations": []
            }
        
        # Group results by field
        field_groups = {}
        for result in validation_results:
            field = result.field
            if field not in field_groups:
                field_groups[field] = []
            field_groups[field].append(result)
        
        # Build consensus for each field
        field_consensus = {}
        for field, results in field_groups.items():
            consensus = await self._build_field_consensus(field, results)
            field_consensus[field.value] = consensus
        
        # Calculate overall consensus
        overall_consensus = await self._calculate_overall_consensus(field_consensus)
        
        return {
            "field_consensus": field_consensus,
            "overall_consensus": overall_consensus,
            "total_sources": len(validation_results),
            "consensus_quality": await self._assess_consensus_quality(field_consensus)
        }
    
    async def _build_field_consensus(self, field: ValidationField, 
                                   results: List[ValidationResult]) -> Dict[str, Any]:
        """
        Build consensus for a specific field.
        
        Args:
            field: Field being validated
            results: List of validation results for this field
            
        Returns:
            Field consensus dictionary
        """
        if not results:
            return {
                "consensus_value": None,
                "consensus_confidence": 0.0,
                "agreement_score": 0.0,
                "conflict_score": 0.0,
                "source_agreement": {},
                "recommendations": []
            }
        
        # Calculate source agreement
        source_agreement = await self._calculate_source_agreement(results)
        
        # Calculate consensus value
        consensus_value = await self._calculate_consensus_value(results)
        
        # Calculate consensus confidence
        consensus_confidence = await self._calculate_consensus_confidence(results, source_agreement)
        
        # Calculate agreement score
        agreement_score = await self._calculate_agreement_score(results)
        
        # Calculate conflict score
        conflict_score = await self._calculate_conflict_score(results)
        
        # Generate recommendations
        recommendations = await self._generate_consensus_recommendations(
            field, results, consensus_confidence, agreement_score, conflict_score
        )
        
        return {
            "consensus_value": consensus_value,
            "consensus_confidence": consensus_confidence,
            "agreement_score": agreement_score,
            "conflict_score": conflict_score,
            "source_agreement": source_agreement,
            "recommendations": recommendations,
            "total_sources": len(results)
        }
    
    async def _calculate_source_agreement(self, results: List[ValidationResult]) -> Dict[str, Any]:
        """
        Calculate agreement between sources.
        
        Args:
            results: List of validation results
            
        Returns:
            Source agreement dictionary
        """
        if len(results) <= 1:
            return {"agreement": 1.0, "sources": []}
        
        # Group results by source
        source_groups = {}
        for result in results:
            for source in result.sources:
                if source not in source_groups:
                    source_groups[source] = []
                source_groups[source].append(result)
        
        # Calculate pairwise agreement
        agreements = []
        source_pairs = []
        
        for source1, results1 in source_groups.items():
            for source2, results2 in source_groups.items():
                if source1 != source2:
                    agreement = await self._calculate_pairwise_agreement(results1, results2)
                    agreements.append(agreement)
                    source_pairs.append((source1, source2))
        
        # Calculate overall agreement
        overall_agreement = statistics.mean(agreements) if agreements else 0.0
        
        return {
            "agreement": overall_agreement,
            "sources": list(source_groups.keys()),
            "pairwise_agreements": dict(zip(source_pairs, agreements))
        }
    
    async def _calculate_pairwise_agreement(self, results1: List[ValidationResult], 
                                          results2: List[ValidationResult]) -> float:
        """
        Calculate agreement between two sets of results.
        
        Args:
            results1: First set of results
            results2: Second set of results
            
        Returns:
            Agreement score (0-1)
        """
        if not results1 or not results2:
            return 0.0
        
        # Compare validation outcomes
        valid1 = [r.is_valid for r in results1]
        valid2 = [r.is_valid for r in results2]
        
        # Calculate agreement on validity
        validity_agreement = sum(v1 == v2 for v1, v2 in zip(valid1, valid2)) / len(valid1)
        
        # Compare confidence scores
        conf1 = [r.confidence_score for r in results1]
        conf2 = [r.confidence_score for r in results2]
        
        # Calculate confidence correlation
        if len(conf1) > 1 and len(conf2) > 1:
            try:
                correlation = statistics.correlation(conf1, conf2)
                confidence_agreement = max(0, correlation)
            except:
                confidence_agreement = 0.5
        else:
            confidence_agreement = 0.5
        
        # Combine agreements
        overall_agreement = (validity_agreement + confidence_agreement) / 2
        
        return overall_agreement
    
    async def _calculate_consensus_value(self, results: List[ValidationResult]) -> Any:
        """
        Calculate consensus value from results.
        
        Args:
            results: List of validation results
            
        Returns:
            Consensus value
        """
        if not results:
            return None
        
        # Get all validated values
        values = [r.validated_value for r in results if r.validated_value is not None]
        
        if not values:
            return None
        
        # For string values, find the most common value
        if all(isinstance(v, str) for v in values):
            # Count occurrences
            value_counts = {}
            for value in values:
                value_counts[value] = value_counts.get(value, 0) + 1
            
            # Return most common value
            return max(value_counts, key=value_counts.get)
        
        # For numeric values, calculate weighted average
        elif all(isinstance(v, (int, float)) for v in values):
            # Weight by confidence scores
            weights = [r.confidence_score for r in results if r.validated_value is not None]
            if weights:
                weighted_sum = sum(v * w for v, w in zip(values, weights))
                total_weight = sum(weights)
                return weighted_sum / total_weight if total_weight > 0 else statistics.mean(values)
            else:
                return statistics.mean(values)
        
        # For other types, return the most common value
        else:
            value_counts = {}
            for value in values:
                value_counts[value] = value_counts.get(value, 0) + 1
            return max(value_counts, key=value_counts.get)
    
    async def _calculate_consensus_confidence(self, results: List[ValidationResult], 
                                           source_agreement: Dict[str, Any]) -> float:
        """
        Calculate consensus confidence score.
        
        Args:
            results: List of validation results
            source_agreement: Source agreement data
            
        Returns:
            Consensus confidence score (0-1)
        """
        if not results:
            return 0.0
        
        # Base confidence from individual results
        individual_confidences = [r.confidence_score for r in results]
        base_confidence = statistics.mean(individual_confidences)
        
        # Source agreement factor
        agreement_factor = source_agreement.get("agreement", 0.5)
        
        # Source reliability factor
        source_reliabilities = []
        for result in results:
            for source in result.sources:
                reliability = self.source_weights.get(source, 0.5)
                source_reliabilities.append(reliability)
        
        reliability_factor = statistics.mean(source_reliabilities) if source_reliabilities else 0.5
        
        # Combine factors
        consensus_confidence = base_confidence * agreement_factor * reliability_factor
        
        return min(1.0, consensus_confidence)
    
    async def _calculate_agreement_score(self, results: List[ValidationResult]) -> float:
        """
        Calculate agreement score between results.
        
        Args:
            results: List of validation results
            
        Returns:
            Agreement score (0-1)
        """
        if len(results) <= 1:
            return 1.0
        
        # Check validity agreement
        validities = [r.is_valid for r in results]
        validity_agreement = sum(validities) / len(validities)
        
        # Check confidence agreement
        confidences = [r.confidence_score for r in results]
        confidence_variance = statistics.variance(confidences) if len(confidences) > 1 else 0
        confidence_agreement = max(0, 1 - confidence_variance)
        
        # Combine agreements
        overall_agreement = (validity_agreement + confidence_agreement) / 2
        
        return overall_agreement
    
    async def _calculate_conflict_score(self, results: List[ValidationResult]) -> float:
        """
        Calculate conflict score between results.
        
        Args:
            results: List of validation results
            
        Returns:
            Conflict score (0-1)
        """
        if len(results) <= 1:
            return 0.0
        
        # Check validity conflicts
        validities = [r.is_valid for r in results]
        validity_conflicts = sum(1 for v in validities if v != validities[0])
        validity_conflict_score = validity_conflicts / len(validities)
        
        # Check value conflicts
        values = [r.validated_value for r in results if r.validated_value is not None]
        if values:
            unique_values = set(values)
            value_conflict_score = 1 - (len(unique_values) / len(values))
        else:
            value_conflict_score = 0.0
        
        # Combine conflict scores
        overall_conflict = (validity_conflict_score + value_conflict_score) / 2
        
        return overall_conflict
    
    async def _generate_consensus_recommendations(self, field: ValidationField, 
                                                results: List[ValidationResult], 
                                                consensus_confidence: float, 
                                                agreement_score: float, 
                                                conflict_score: float) -> List[str]:
        """
        Generate recommendations based on consensus analysis.
        
        Args:
            field: Field being validated
            results: List of validation results
            consensus_confidence: Consensus confidence score
            agreement_score: Agreement score
            conflict_score: Conflict score
            
        Returns:
            List of recommendations
        """
        recommendations = []
        
        # Low consensus confidence
        if consensus_confidence < 0.5:
            recommendations.append(f"Low consensus confidence for {field.value}. Consider additional validation sources.")
        
        # Low agreement
        if agreement_score < 0.6:
            recommendations.append(f"Low agreement between sources for {field.value}. Review source reliability.")
        
        # High conflict
        if conflict_score > 0.5:
            recommendations.append(f"High conflict between sources for {field.value}. Manual review recommended.")
        
        # Missing sources
        if len(results) < 2:
            recommendations.append(f"Limited sources for {field.value}. Consider adding more validation sources.")
        
        # High confidence with low agreement (suspicious)
        if consensus_confidence > 0.8 and agreement_score < 0.4:
            recommendations.append(f"High confidence but low agreement for {field.value}. Verify source accuracy.")
        
        return recommendations
    
    async def _calculate_overall_consensus(self, field_consensus: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate overall consensus across all fields.
        
        Args:
            field_consensus: Field consensus data
            
        Returns:
            Overall consensus dictionary
        """
        if not field_consensus:
            return {
                "overall_confidence": 0.0,
                "overall_agreement": 0.0,
                "overall_conflict": 0.0,
                "field_count": 0
            }
        
        # Calculate overall metrics
        confidences = [data["consensus_confidence"] for data in field_consensus.values()]
        agreements = [data["agreement_score"] for data in field_consensus.values()]
        conflicts = [data["conflict_score"] for data in field_consensus.values()]
        
        overall_confidence = statistics.mean(confidences)
        overall_agreement = statistics.mean(agreements)
        overall_conflict = statistics.mean(conflicts)
        
        return {
            "overall_confidence": overall_confidence,
            "overall_agreement": overall_agreement,
            "overall_conflict": overall_conflict,
            "field_count": len(field_consensus),
            "quality_score": (overall_confidence + overall_agreement - overall_conflict) / 2
        }
    
    async def _assess_consensus_quality(self, field_consensus: Dict[str, Any]) -> Dict[str, Any]:
        """
        Assess the quality of consensus across fields.
        
        Args:
            field_consensus: Field consensus data
            
        Returns:
            Quality assessment dictionary
        """
        if not field_consensus:
            return {
                "quality": "poor",
                "issues": ["No consensus data available"],
                "recommendations": ["Add validation sources"]
            }
        
        # Analyze quality indicators
        issues = []
        recommendations = []
        
        # Check for low confidence fields
        low_confidence_fields = [
            field for field, data in field_consensus.items() 
            if data["consensus_confidence"] < 0.5
        ]
        
        if low_confidence_fields:
            issues.append(f"Low confidence in fields: {', '.join(low_confidence_fields)}")
            recommendations.append("Improve validation sources for low confidence fields")
        
        # Check for high conflict fields
        high_conflict_fields = [
            field for field, data in field_consensus.items() 
            if data["conflict_score"] > 0.5
        ]
        
        if high_conflict_fields:
            issues.append(f"High conflict in fields: {', '.join(high_conflict_fields)}")
            recommendations.append("Resolve conflicts in high conflict fields")
        
        # Check for low agreement fields
        low_agreement_fields = [
            field for field, data in field_consensus.items() 
            if data["agreement_score"] < 0.6
        ]
        
        if low_agreement_fields:
            issues.append(f"Low agreement in fields: {', '.join(low_agreement_fields)}")
            recommendations.append("Review source reliability for low agreement fields")
        
        # Determine overall quality
        avg_confidence = statistics.mean([data["consensus_confidence"] for data in field_consensus.values()])
        avg_agreement = statistics.mean([data["agreement_score"] for data in field_consensus.values()])
        avg_conflict = statistics.mean([data["conflict_score"] for data in field_consensus.values()])
        
        quality_score = (avg_confidence + avg_agreement - avg_conflict) / 2
        
        if quality_score >= 0.8:
            quality = "excellent"
        elif quality_score >= 0.6:
            quality = "good"
        elif quality_score >= 0.4:
            quality = "fair"
        else:
            quality = "poor"
        
        return {
            "quality": quality,
            "quality_score": quality_score,
            "issues": issues,
            "recommendations": recommendations,
            "metrics": {
                "average_confidence": avg_confidence,
                "average_agreement": avg_agreement,
                "average_conflict": avg_conflict
            }
        }
