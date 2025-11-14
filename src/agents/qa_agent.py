"""
Quality Assurance Agent for sophisticated scoring and validation.
"""

import asyncio
import statistics
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple
import numpy as np
from scipy import stats

from .base_agent import BaseAgent
from ..core.models import Provider, ValidationResult, ValidationTask
from ..core.enums import ValidationField, ConfidenceLevel, DataSource
from ..core.exceptions import ValidationError, ConfidenceError
from ..utils.logger import get_logger
from ..scoring.confidence_engine import ConfidenceEngine
from ..scoring.fuzzy_matcher import FuzzyMatcher
from ..scoring.anomaly_detector import AnomalyDetector
from ..scoring.consensus_builder import ConsensusBuilder
from ..scoring.reliability_tracker import ReliabilityTracker


class QAAgent(BaseAgent):
    """
    Quality Assurance Agent for sophisticated scoring and validation.
    
    Features:
    - Bayesian confidence calculation
    - Fuzzy string matching (multiple algorithms)
    - Data freshness weighting
    - Source reliability scoring
    - Cross-validation consensus
    - Anomaly detection (Z-score, IQR)
    - Explainable confidence breakdown
    """
    
    def __init__(self):
        super().__init__("qa_agent", max_retries=3, timeout=300)
        
        # Initialize scoring components
        self.confidence_engine = ConfidenceEngine()
        self.fuzzy_matcher = FuzzyMatcher()
        self.anomaly_detector = AnomalyDetector()
        self.consensus_builder = ConsensusBuilder()
        self.reliability_tracker = ReliabilityTracker()
        
        # Source reliability weights
        self.source_weights = {
            DataSource.NPI_REGISTRY: 0.9,
            DataSource.CMS_DIRECTORY: 0.8,
            DataSource.STATE_BOARD: 0.85,
            DataSource.HOSPITAL_AFFILIATION: 0.7,
            DataSource.WEB_SCRAPING: 0.6,
            DataSource.MANUAL_ENTRY: 0.5
        }
        
        self.logger.info("QA Agent initialized")
    
    async def execute(self, task: ValidationTask) -> Dict[str, Any]:
        """
        Execute QA validation task.
        
        Args:
            task: Validation task to execute
            
        Returns:
            QA validation results
        """
        self.logger.info(f"Executing QA task {task.task_id}")
        
        # Get provider data
        provider = await self._get_provider(task.provider_id)
        if not provider:
            raise ValidationError(f"Provider {task.provider_id} not found")
        
        # Perform QA validation
        qa_results = await self._perform_qa_validation(provider)
        
        return {
            "task_id": task.task_id,
            "provider_id": task.provider_id,
            "qa_results": qa_results,
            "status": "completed"
        }
    
    async def validate_provider(self, provider: Provider) -> List[ValidationResult]:
        """
        Perform QA validation on a healthcare provider.
        
        Args:
            provider: Provider to validate
            
        Returns:
            List of QA validation results
        """
        self.logger.info(f"Performing QA validation for provider {provider.id}")
        
        results = []
        
        # Get all validation results for this provider
        validation_results = provider.validation_results
        
        for field, result in validation_results.items():
            try:
                # Perform QA analysis on the validation result
                qa_result = await self._analyze_validation_result(field, result, provider)
                results.append(qa_result)
            except Exception as e:
                self.logger.error(f"Error in QA analysis for {field}: {e}")
                # Create error result
                error_result = ValidationResult(
                    field=field,
                    is_valid=False,
                    confidence_score=0.0,
                    confidence_level=ConfidenceLevel.VERY_LOW,
                    original_value=result.original_value,
                    errors=[f"QA analysis failed: {str(e)}"]
                )
                results.append(error_result)
        
        return results
    
    async def _perform_qa_validation(self, provider: Provider) -> Dict[str, Any]:
        """
        Perform comprehensive QA validation.
        
        Args:
            provider: Provider to validate
            
        Returns:
            QA validation results
        """
        qa_results = {
            "overall_confidence": 0.0,
            "field_scores": {},
            "anomalies": [],
            "recommendations": [],
            "data_quality_metrics": {}
        }
        
        # Calculate overall confidence
        overall_confidence = await self._calculate_overall_confidence(provider)
        qa_results["overall_confidence"] = overall_confidence
        
        # Analyze each field
        for field, result in provider.validation_results.items():
            field_analysis = await self._analyze_field_quality(field, result, provider)
            qa_results["field_scores"][field.value] = field_analysis
        
        # Detect anomalies
        anomalies = await self._detect_anomalies(provider)
        qa_results["anomalies"] = anomalies
        
        # Generate recommendations
        recommendations = await self._generate_recommendations(provider, qa_results)
        qa_results["recommendations"] = recommendations
        
        # Calculate data quality metrics
        quality_metrics = await self._calculate_quality_metrics(provider)
        qa_results["data_quality_metrics"] = quality_metrics
        
        return qa_results
    
    async def _analyze_validation_result(self, field: ValidationField, 
                                       result: ValidationResult, 
                                       provider: Provider) -> ValidationResult:
        """
        Analyze a validation result for quality assurance.
        
        Args:
            field: Field being validated
            result: Original validation result
            provider: Provider being validated
            
        Returns:
            Enhanced validation result with QA analysis
        """
        # Calculate enhanced confidence score
        enhanced_confidence = await self._calculate_enhanced_confidence(field, result, provider)
        
        # Detect anomalies in the result
        anomalies = await self._detect_result_anomalies(field, result, provider)
        
        # Calculate source consensus
        consensus_score = await self._calculate_source_consensus(result)
        
        # Calculate data freshness score
        freshness_score = await self._calculate_freshness_score(result)
        
        # Combine all factors for final confidence
        final_confidence = self._combine_confidence_factors(
            enhanced_confidence, consensus_score, freshness_score, anomalies
        )
        
        # Create enhanced result
        enhanced_result = ValidationResult(
            field=field,
            is_valid=result.is_valid and final_confidence > 0.5,
            confidence_score=final_confidence,
            confidence_level=self._get_confidence_level(final_confidence),
            original_value=result.original_value,
            validated_value=result.validated_value,
            sources=result.sources,
            errors=result.errors + [f"Anomaly detected: {a}" for a in anomalies],
            warnings=result.warnings + [f"Low consensus: {consensus_score:.2f}" if consensus_score < 0.7 else ""]
        )
        
        return enhanced_result
    
    async def _calculate_overall_confidence(self, provider: Provider) -> float:
        """
        Calculate overall confidence score for the provider.
        
        Args:
            provider: Provider to analyze
            
        Returns:
            Overall confidence score (0-1)
        """
        if not provider.validation_results:
            return 0.0
        
        # Get all confidence scores
        confidence_scores = [
            result.confidence_score 
            for result in provider.validation_results.values()
        ]
        
        # Calculate weighted average based on field importance
        field_weights = {
            ValidationField.NPI: 0.3,
            ValidationField.NAME: 0.2,
            ValidationField.ADDRESS: 0.2,
            ValidationField.PHONE: 0.15,
            ValidationField.EMAIL: 0.1,
            ValidationField.WEBSITE: 0.05
        }
        
        weighted_sum = 0.0
        total_weight = 0.0
        
        for field, result in provider.validation_results.items():
            weight = field_weights.get(field, 0.1)
            weighted_sum += result.confidence_score * weight
            total_weight += weight
        
        return weighted_sum / total_weight if total_weight > 0 else 0.0
    
    async def _analyze_field_quality(self, field: ValidationField, 
                                    result: ValidationResult, 
                                    provider: Provider) -> Dict[str, Any]:
        """
        Analyze quality of a specific field.
        
        Args:
            field: Field being analyzed
            result: Validation result
            provider: Provider being analyzed
            
        Returns:
            Field quality analysis
        """
        analysis = {
            "confidence_score": result.confidence_score,
            "is_valid": result.is_valid,
            "source_reliability": 0.0,
            "data_consistency": 0.0,
            "freshness": 0.0,
            "completeness": 0.0,
            "anomalies": []
        }
        
        # Calculate source reliability
        if result.sources:
            source_scores = [self.source_weights.get(source, 0.5) for source in result.sources]
            analysis["source_reliability"] = statistics.mean(source_scores)
        else:
            analysis["source_reliability"] = 0.0
        
        # Calculate data consistency
        analysis["data_consistency"] = await self._calculate_consistency_score(field, result, provider)
        
        # Calculate freshness
        analysis["freshness"] = await self._calculate_freshness_score(result)
        
        # Calculate completeness
        analysis["completeness"] = 1.0 if result.validated_value else 0.0
        
        # Detect anomalies
        anomalies = await self._detect_result_anomalies(field, result, provider)
        analysis["anomalies"] = anomalies
        
        return analysis
    
    async def _detect_anomalies(self, provider: Provider) -> List[Dict[str, Any]]:
        """
        Detect anomalies in provider data.
        
        Args:
            provider: Provider to analyze
            
        Returns:
            List of detected anomalies
        """
        anomalies = []
        
        # Check for missing critical fields
        critical_fields = [ValidationField.NPI, ValidationField.NAME, ValidationField.ADDRESS]
        for field in critical_fields:
            if field not in provider.validation_results:
                anomalies.append({
                    "type": "missing_critical_field",
                    "field": field.value,
                    "severity": "high",
                    "description": f"Missing critical field: {field.value}"
                })
        
        # Check for low confidence scores
        for field, result in provider.validation_results.items():
            if result.confidence_score < 0.3:
                anomalies.append({
                    "type": "low_confidence",
                    "field": field.value,
                    "severity": "medium",
                    "description": f"Low confidence score ({result.confidence_score:.2f}) for {field.value}"
                })
        
        # Check for inconsistent data
        inconsistencies = await self._detect_data_inconsistencies(provider)
        anomalies.extend(inconsistencies)
        
        return anomalies
    
    async def _detect_data_inconsistencies(self, provider: Provider) -> List[Dict[str, Any]]:
        """
        Detect data inconsistencies.
        
        Args:
            provider: Provider to analyze
            
        Returns:
            List of data inconsistencies
        """
        inconsistencies = []
        
        # Check name consistency
        if ValidationField.NAME in provider.validation_results:
            name_result = provider.validation_results[ValidationField.NAME]
            if name_result.original_value != name_result.validated_value:
                inconsistencies.append({
                    "type": "name_inconsistency",
                    "field": "name",
                    "severity": "medium",
                    "description": f"Name changed from '{name_result.original_value}' to '{name_result.validated_value}'"
                })
        
        # Check address consistency
        if ValidationField.ADDRESS in provider.validation_results:
            address_result = provider.validation_results[ValidationField.ADDRESS]
            if address_result.original_value != address_result.validated_value:
                inconsistencies.append({
                    "type": "address_inconsistency",
                    "field": "address",
                    "severity": "medium",
                    "description": "Address information was updated during validation"
                })
        
        return inconsistencies
    
    async def _generate_recommendations(self, provider: Provider, 
                                      qa_results: Dict[str, Any]) -> List[str]:
        """
        Generate recommendations based on QA analysis.
        
        Args:
            provider: Provider being analyzed
            qa_results: QA analysis results
            
        Returns:
            List of recommendations
        """
        recommendations = []
        
        # Check overall confidence
        if qa_results["overall_confidence"] < 0.7:
            recommendations.append("Overall confidence is low. Consider manual review.")
        
        # Check for anomalies
        if qa_results["anomalies"]:
            high_severity_anomalies = [a for a in qa_results["anomalies"] if a["severity"] == "high"]
            if high_severity_anomalies:
                recommendations.append("High severity anomalies detected. Immediate attention required.")
        
        # Check field-specific issues
        for field, analysis in qa_results["field_scores"].items():
            if analysis["confidence_score"] < 0.5:
                recommendations.append(f"Low confidence for {field}. Consider additional validation.")
            
            if analysis["source_reliability"] < 0.6:
                recommendations.append(f"Low source reliability for {field}. Verify with authoritative sources.")
        
        return recommendations
    
    async def _calculate_quality_metrics(self, provider: Provider) -> Dict[str, float]:
        """
        Calculate data quality metrics.
        
        Args:
            provider: Provider to analyze
            
        Returns:
            Quality metrics dictionary
        """
        metrics = {
            "completeness": 0.0,
            "accuracy": 0.0,
            "consistency": 0.0,
            "freshness": 0.0,
            "reliability": 0.0
        }
        
        if not provider.validation_results:
            return metrics
        
        # Calculate completeness
        total_fields = len(provider.validation_results)
        valid_fields = sum(1 for r in provider.validation_results.values() if r.is_valid)
        metrics["completeness"] = valid_fields / total_fields if total_fields > 0 else 0.0
        
        # Calculate accuracy (average confidence score)
        confidence_scores = [r.confidence_score for r in provider.validation_results.values()]
        metrics["accuracy"] = statistics.mean(confidence_scores) if confidence_scores else 0.0
        
        # Calculate consistency (based on source agreement)
        consistency_scores = []
        for result in provider.validation_results.values():
            if len(result.sources) > 1:
                # Multiple sources - check for agreement
                consistency_scores.append(0.8)  # Simplified
            else:
                consistency_scores.append(0.5)
        metrics["consistency"] = statistics.mean(consistency_scores) if consistency_scores else 0.0
        
        # Calculate freshness (based on timestamp)
        now = datetime.utcnow()
        freshness_scores = []
        for result in provider.validation_results.values():
            age_hours = (now - result.timestamp).total_seconds() / 3600
            freshness = max(0, 1 - (age_hours / 24))  # Decay over 24 hours
            freshness_scores.append(freshness)
        metrics["freshness"] = statistics.mean(freshness_scores) if freshness_scores else 0.0
        
        # Calculate reliability (based on source weights)
        reliability_scores = []
        for result in provider.validation_results.values():
            if result.sources:
                source_scores = [self.source_weights.get(source, 0.5) for source in result.sources]
                reliability_scores.append(statistics.mean(source_scores))
            else:
                reliability_scores.append(0.0)
        metrics["reliability"] = statistics.mean(reliability_scores) if reliability_scores else 0.0
        
        return metrics
    
    async def _calculate_enhanced_confidence(self, field: ValidationField, 
                                           result: ValidationResult, 
                                           provider: Provider) -> float:
        """Calculate enhanced confidence score with reliability learning."""
        # Get base confidence from confidence engine
        base_confidence = await self.confidence_engine.calculate_confidence(field, result, provider)
        
        # Apply source reliability weighting
        if result.sources:
            reliability_scores = []
            for source in result.sources:
                reliability = await self.reliability_tracker.get_reliability(source.value)
                reliability_scores.append(reliability)
            
            # Weight confidence by source reliability
            avg_reliability = sum(reliability_scores) / len(reliability_scores)
            enhanced_confidence = base_confidence * avg_reliability
            
            # Learn from this validation result
            await self._learn_from_validation(field, result, provider, enhanced_confidence)
            
            return enhanced_confidence
        
        return base_confidence
    
    async def _detect_result_anomalies(self, field: ValidationField, 
                                      result: ValidationResult, 
                                      provider: Provider) -> List[str]:
        """Detect anomalies in a validation result."""
        anomalies = []
        
        # Check for very low confidence
        if result.confidence_score < 0.2:
            anomalies.append("Very low confidence score")
        
        # Check for missing sources
        if not result.sources:
            anomalies.append("No validation sources")
        
        # Check for high error count
        if len(result.errors) > 3:
            anomalies.append("High error count")
        
        return anomalies
    
    async def _calculate_source_consensus(self, result: ValidationResult) -> float:
        """Calculate consensus among sources."""
        if len(result.sources) <= 1:
            return 0.5  # No consensus possible
        
        # Simplified consensus calculation
        # In practice, this would be more sophisticated
        return 0.8 if len(result.sources) > 2 else 0.6
    
    async def _calculate_freshness_score(self, result: ValidationResult) -> float:
        """Calculate data freshness score."""
        now = datetime.utcnow()
        age_hours = (now - result.timestamp).total_seconds() / 3600
        
        # Decay over 24 hours
        return max(0, 1 - (age_hours / 24))
    
    async def _calculate_consistency_score(self, field: ValidationField, 
                                        result: ValidationResult, 
                                        provider: Provider) -> float:
        """Calculate data consistency score."""
        # Simplified consistency calculation
        if result.original_value == result.validated_value:
            return 1.0
        else:
            return 0.7  # Some change occurred
    
    def _combine_confidence_factors(self, enhanced_confidence: float, 
                                  consensus_score: float, 
                                  freshness_score: float, 
                                  anomalies: List[str]) -> float:
        """Combine all confidence factors."""
        # Weighted combination
        base_score = enhanced_confidence * 0.4
        consensus_bonus = consensus_score * 0.3
        freshness_bonus = freshness_score * 0.2
        anomaly_penalty = len(anomalies) * 0.1
        
        final_score = base_score + consensus_bonus + freshness_bonus - anomaly_penalty
        return max(0.0, min(1.0, final_score))
    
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
    
    async def _learn_from_validation(self, field: ValidationField, result: ValidationResult, 
                                    provider: Provider, confidence_score: float):
        """
        Learn from validation results to improve source reliability.
        
        Args:
            field: Field being validated
            result: Validation result
            provider: Provider being validated
            confidence_score: Calculated confidence score
        """
        try:
            # Determine if the validation was accurate
            # This is a simplified heuristic - in practice, you'd have more sophisticated accuracy detection
            was_accurate = self._determine_accuracy(field, result, provider)
            
            # Update reliability for each source
            for source in result.sources:
                await self.reliability_tracker.update_reliability(
                    source.value, was_accurate, confidence_score
                )
            
            self.logger.info(
                f"Learned from validation: {field.value} for provider {provider.id}, "
                f"accuracy: {was_accurate}, confidence: {confidence_score:.3f}"
            )
            
        except Exception as e:
            self.logger.error(f"Error in learning from validation: {e}")
    
    def _determine_accuracy(self, field: ValidationField, result: ValidationResult, 
                          provider: Provider) -> bool:
        """
        Determine if a validation result was accurate.
        
        This is a simplified heuristic. In practice, you'd have more sophisticated methods:
        - Manual review feedback
        - Cross-validation with multiple sources
        - Historical accuracy patterns
        - External verification
        
        Args:
            field: Field being validated
            result: Validation result
            provider: Provider being validated
            
        Returns:
            True if the validation was accurate
        """
        # Simplified accuracy determination
        # High confidence + valid result = likely accurate
        if result.confidence_score > 0.8 and result.is_valid:
            return True
        
        # Low confidence or invalid result = likely inaccurate
        if result.confidence_score < 0.4 or not result.is_valid:
            return False
        
        # Medium confidence - use additional heuristics
        if result.confidence_score >= 0.4 and result.confidence_score <= 0.8:
            # Check if original and validated values are similar
            if result.original_value and result.validated_value:
                if result.original_value == result.validated_value:
                    return True
                # Use fuzzy matching for similarity
                similarity = self.fuzzy_matcher.calculate_similarity(
                    str(result.original_value), 
                    str(result.validated_value)
                )
                return similarity > 0.7
        
        # Default to neutral
        return result.confidence_score > 0.5
    
    async def get_reliability_insights(self) -> Dict[str, Any]:
        """
        Get reliability insights for the QA agent.
        
        Returns:
            Reliability insights dictionary
        """
        try:
            # Get learning progress
            learning_progress = await self.reliability_tracker.get_learning_progress()
            
            # Get source ranking
            source_ranking = await self.reliability_tracker.get_source_ranking()
            
            # Get insights for each source
            source_insights = {}
            for source in source_ranking[:5]:  # Top 5 sources
                insights = await self.reliability_tracker.get_source_insights(source["source_name"])
                source_insights[source["source_name"]] = insights
            
            return {
                "learning_progress": learning_progress,
                "source_ranking": source_ranking,
                "top_sources": source_insights,
                "total_sources": len(source_ranking),
                "average_reliability": learning_progress.get("average_reliability", 0.5)
            }
            
        except Exception as e:
            self.logger.error(f"Error getting reliability insights: {e}")
            return {
                "learning_progress": {},
                "source_ranking": [],
                "top_sources": {},
                "total_sources": 0,
                "average_reliability": 0.5
            }
    
    async def _get_provider(self, provider_id: str) -> Optional[Provider]:
        """Get provider by ID (mock implementation)."""
        # This would query the database
        return None
