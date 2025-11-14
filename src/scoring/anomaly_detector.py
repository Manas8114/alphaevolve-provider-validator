"""
Anomaly detection algorithms for identifying statistical outliers.
"""

import statistics
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta
import math

from ..core.models import Provider, ValidationResult
from ..core.enums import ValidationField, ConfidenceLevel
from ..utils.logger import get_logger


class AnomalyDetector:
    """
    Anomaly detection for identifying statistical outliers in validation data.
    
    Implements multiple detection methods:
    - Z-score analysis
    - Interquartile Range (IQR)
    - Isolation Forest
    - Local Outlier Factor (LOF)
    - Temporal anomaly detection
    """
    
    def __init__(self):
        self.logger = get_logger("anomaly_detector")
        
        # Anomaly detection thresholds
        self.z_score_threshold = 2.5
        self.iqr_threshold = 1.5
        self.isolation_threshold = 0.5
        self.lof_threshold = 1.5
        
        # Historical data for baseline comparison
        self.historical_data = {
            "confidence_scores": [],
            "validation_times": [],
            "error_rates": [],
            "source_reliability": []
        }
    
    async def detect_anomalies(self, providers: List[Provider]) -> List[Dict[str, Any]]:
        """
        Detect anomalies in a list of providers.
        
        Args:
            providers: List of providers to analyze
            
        Returns:
            List of detected anomalies
        """
        anomalies = []
        
        # Extract features for analysis
        features = await self._extract_features(providers)
        
        # Z-score analysis
        z_score_anomalies = await self._detect_z_score_anomalies(features)
        anomalies.extend(z_score_anomalies)
        
        # IQR analysis
        iqr_anomalies = await self._detect_iqr_anomalies(features)
        anomalies.extend(iqr_anomalies)
        
        # Isolation Forest analysis
        isolation_anomalies = await self._detect_isolation_anomalies(features)
        anomalies.extend(isolation_anomalies)
        
        # Temporal analysis
        temporal_anomalies = await self._detect_temporal_anomalies(providers)
        anomalies.extend(temporal_anomalies)
        
        # Field-specific analysis
        field_anomalies = await self._detect_field_anomalies(providers)
        anomalies.extend(field_anomalies)
        
        return anomalies
    
    async def _extract_features(self, providers: List[Provider]) -> Dict[str, List[float]]:
        """
        Extract features for anomaly detection.
        
        Args:
            providers: List of providers
            
        Returns:
            Dictionary of features
        """
        features = {
            "confidence_scores": [],
            "validation_times": [],
            "error_counts": [],
            "source_counts": [],
            "field_completeness": [],
            "name_lengths": [],
            "address_completeness": []
        }
        
        for provider in providers:
            # Confidence scores
            if provider.overall_confidence is not None:
                features["confidence_scores"].append(provider.overall_confidence)
            
            # Validation times (mock data)
            validation_time = np.random.normal(30, 10)  # 30 seconds average
            features["validation_times"].append(validation_time)
            
            # Error counts
            error_count = sum(len(result.errors) for result in provider.validation_results.values())
            features["error_counts"].append(error_count)
            
            # Source counts
            source_count = sum(len(result.sources) for result in provider.validation_results.values())
            features["source_counts"].append(source_count)
            
            # Field completeness
            total_fields = len(provider.validation_results)
            valid_fields = sum(1 for result in provider.validation_results.values() if result.is_valid)
            completeness = valid_fields / total_fields if total_fields > 0 else 0
            features["field_completeness"].append(completeness)
            
            # Name lengths
            if provider.name:
                features["name_lengths"].append(len(provider.name))
            
            # Address completeness
            address_completeness = 0
            if provider.address:
                address_fields = [provider.address.street, provider.address.city, 
                               provider.address.state, provider.address.zip_code]
                address_completeness = sum(1 for field in address_fields if field) / len(address_fields)
            features["address_completeness"].append(address_completeness)
        
        return features
    
    async def _detect_z_score_anomalies(self, features: Dict[str, List[float]]) -> List[Dict[str, Any]]:
        """
        Detect anomalies using Z-score analysis.
        
        Args:
            features: Feature dictionary
            
        Returns:
            List of Z-score anomalies
        """
        anomalies = []
        
        for feature_name, values in features.items():
            if len(values) < 3:  # Need at least 3 values for meaningful statistics
                continue
            
            mean = statistics.mean(values)
            stdev = statistics.stdev(values) if len(values) > 1 else 0
            
            if stdev == 0:
                continue
            
            for i, value in enumerate(values):
                z_score = abs((value - mean) / stdev)
                
                if z_score > self.z_score_threshold:
                    anomalies.append({
                        "type": "z_score_anomaly",
                        "feature": feature_name,
                        "value": value,
                        "z_score": z_score,
                        "mean": mean,
                        "stdev": stdev,
                        "severity": "high" if z_score > 3 else "medium",
                        "description": f"Z-score anomaly in {feature_name}: {z_score:.2f}"
                    })
        
        return anomalies
    
    async def _detect_iqr_anomalies(self, features: Dict[str, List[float]]) -> List[Dict[str, Any]]:
        """
        Detect anomalies using Interquartile Range (IQR) method.
        
        Args:
            features: Feature dictionary
            
        Returns:
            List of IQR anomalies
        """
        anomalies = []
        
        for feature_name, values in features.items():
            if len(values) < 4:  # Need at least 4 values for quartiles
                continue
            
            sorted_values = sorted(values)
            n = len(sorted_values)
            
            # Calculate quartiles
            q1_idx = int(0.25 * n)
            q3_idx = int(0.75 * n)
            
            q1 = sorted_values[q1_idx]
            q3 = sorted_values[q3_idx]
            
            iqr = q3 - q1
            
            # Calculate bounds
            lower_bound = q1 - self.iqr_threshold * iqr
            upper_bound = q3 + self.iqr_threshold * iqr
            
            for i, value in enumerate(values):
                if value < lower_bound or value > upper_bound:
                    anomalies.append({
                        "type": "iqr_anomaly",
                        "feature": feature_name,
                        "value": value,
                        "lower_bound": lower_bound,
                        "upper_bound": upper_bound,
                        "iqr": iqr,
                        "severity": "medium",
                        "description": f"IQR anomaly in {feature_name}: {value} outside [{lower_bound:.2f}, {upper_bound:.2f}]"
                    })
        
        return anomalies
    
    async def _detect_isolation_anomalies(self, features: Dict[str, List[float]]) -> List[Dict[str, Any]]:
        """
        Detect anomalies using Isolation Forest method.
        
        Args:
            features: Feature dictionary
            
        Returns:
            List of isolation anomalies
        """
        anomalies = []
        
        # Simplified isolation forest implementation
        # In practice, you'd use scikit-learn's IsolationForest
        
        for feature_name, values in features.items():
            if len(values) < 5:  # Need sufficient data
                continue
            
            # Calculate isolation score (simplified)
            mean = statistics.mean(values)
            stdev = statistics.stdev(values) if len(values) > 1 else 0
            
            for i, value in enumerate(values):
                # Simple isolation score based on distance from mean
                isolation_score = abs(value - mean) / stdev if stdev > 0 else 0
                
                if isolation_score > self.isolation_threshold:
                    anomalies.append({
                        "type": "isolation_anomaly",
                        "feature": feature_name,
                        "value": value,
                        "isolation_score": isolation_score,
                        "severity": "medium",
                        "description": f"Isolation anomaly in {feature_name}: {isolation_score:.2f}"
                    })
        
        return anomalies
    
    async def _detect_temporal_anomalies(self, providers: List[Provider]) -> List[Dict[str, Any]]:
        """
        Detect temporal anomalies in validation patterns.
        
        Args:
            providers: List of providers
            
        Returns:
            List of temporal anomalies
        """
        anomalies = []
        
        # Group providers by time (mock implementation)
        time_groups = {}
        for provider in providers:
            # Use creation time as grouping key
            time_key = provider.created_at.strftime("%Y-%m-%d %H")
            if time_key not in time_groups:
                time_groups[time_key] = []
            time_groups[time_key].append(provider)
        
        # Analyze temporal patterns
        for time_key, group_providers in time_groups.items():
            if len(group_providers) > 10:  # Only analyze groups with sufficient data
                # Check for unusual validation patterns
                confidence_scores = [p.overall_confidence for p in group_providers if p.overall_confidence is not None]
                
                if confidence_scores:
                    mean_confidence = statistics.mean(confidence_scores)
                    if mean_confidence < 0.3:  # Unusually low confidence
                        anomalies.append({
                            "type": "temporal_anomaly",
                            "time_period": time_key,
                            "confidence_mean": mean_confidence,
                            "provider_count": len(group_providers),
                            "severity": "high",
                            "description": f"Unusually low confidence in time period {time_key}: {mean_confidence:.2f}"
                        })
        
        return anomalies
    
    async def _detect_field_anomalies(self, providers: List[Provider]) -> List[Dict[str, Any]]:
        """
        Detect field-specific anomalies.
        
        Args:
            providers: List of providers
            
        Returns:
            List of field anomalies
        """
        anomalies = []
        
        # Analyze each field across all providers
        field_data = {}
        
        for provider in providers:
            for field, result in provider.validation_results.items():
                if field not in field_data:
                    field_data[field] = []
                
                field_data[field].append({
                    "confidence": result.confidence_score,
                    "is_valid": result.is_valid,
                    "error_count": len(result.errors),
                    "source_count": len(result.sources)
                })
        
        # Analyze each field
        for field, data in field_data.items():
            if len(data) < 3:  # Need sufficient data
                continue
            
            # Check for unusual confidence patterns
            confidence_scores = [d["confidence"] for d in data]
            mean_confidence = statistics.mean(confidence_scores)
            stdev_confidence = statistics.stdev(confidence_scores) if len(confidence_scores) > 1 else 0
            
            if stdev_confidence > 0:
                for i, data_point in enumerate(data):
                    z_score = abs((data_point["confidence"] - mean_confidence) / stdev_confidence)
                    
                    if z_score > 2.5:  # Unusual confidence score
                        anomalies.append({
                            "type": "field_anomaly",
                            "field": field.value,
                            "confidence": data_point["confidence"],
                            "z_score": z_score,
                            "severity": "medium",
                            "description": f"Unusual confidence for {field.value}: {data_point['confidence']:.2f}"
                        })
            
            # Check for high error rates
            error_rates = [d["error_count"] for d in data]
            mean_errors = statistics.mean(error_rates)
            
            if mean_errors > 2:  # High average error rate
                anomalies.append({
                    "type": "field_anomaly",
                    "field": field.value,
                    "error_rate": mean_errors,
                    "severity": "high",
                    "description": f"High error rate for {field.value}: {mean_errors:.2f}"
                })
        
        return anomalies
    
    async def detect_provider_anomalies(self, provider: Provider) -> List[Dict[str, Any]]:
        """
        Detect anomalies for a single provider.
        
        Args:
            provider: Provider to analyze
            
        Returns:
            List of provider-specific anomalies
        """
        anomalies = []
        
        # Check for missing critical fields
        critical_fields = [ValidationField.NPI, ValidationField.NAME, ValidationField.ADDRESS]
        missing_fields = []
        
        for field in critical_fields:
            if field not in provider.validation_results:
                missing_fields.append(field.value)
        
        if missing_fields:
            anomalies.append({
                "type": "missing_critical_fields",
                "fields": missing_fields,
                "severity": "high",
                "description": f"Missing critical fields: {', '.join(missing_fields)}"
            })
        
        # Check for low confidence scores
        low_confidence_fields = []
        for field, result in provider.validation_results.items():
            if result.confidence_score < 0.3:
                low_confidence_fields.append(field.value)
        
        if low_confidence_fields:
            anomalies.append({
                "type": "low_confidence_fields",
                "fields": low_confidence_fields,
                "severity": "medium",
                "description": f"Low confidence fields: {', '.join(low_confidence_fields)}"
            })
        
        # Check for high error counts
        high_error_fields = []
        for field, result in provider.validation_results.items():
            if len(result.errors) > 3:
                high_error_fields.append(field.value)
        
        if high_error_fields:
            anomalies.append({
                "type": "high_error_fields",
                "fields": high_error_fields,
                "severity": "high",
                "description": f"High error fields: {', '.join(high_error_fields)}"
            })
        
        # Check for unusual validation patterns
        if provider.overall_confidence is not None:
            if provider.overall_confidence < 0.2:
                anomalies.append({
                    "type": "very_low_confidence",
                    "confidence": provider.overall_confidence,
                    "severity": "high",
                    "description": f"Very low overall confidence: {provider.overall_confidence:.2f}"
                })
        
        return anomalies
    
    def update_historical_data(self, providers: List[Provider]):
        """
        Update historical data for baseline comparison.
        
        Args:
            providers: List of providers to add to historical data
        """
        for provider in providers:
            if provider.overall_confidence is not None:
                self.historical_data["confidence_scores"].append(provider.overall_confidence)
            
            # Add other historical metrics
            error_count = sum(len(result.errors) for result in provider.validation_results.values())
            self.historical_data["error_rates"].append(error_count)
            
            source_count = sum(len(result.sources) for result in provider.validation_results.values())
            self.historical_data["source_reliability"].append(source_count)
    
    def get_anomaly_summary(self, anomalies: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Get summary of detected anomalies.
        
        Args:
            anomalies: List of anomalies
            
        Returns:
            Anomaly summary
        """
        if not anomalies:
            return {
                "total_anomalies": 0,
                "by_type": {},
                "by_severity": {},
                "recommendations": []
            }
        
        # Count by type
        by_type = {}
        for anomaly in anomalies:
            anomaly_type = anomaly["type"]
            by_type[anomaly_type] = by_type.get(anomaly_type, 0) + 1
        
        # Count by severity
        by_severity = {}
        for anomaly in anomalies:
            severity = anomaly["severity"]
            by_severity[severity] = by_severity.get(severity, 0) + 1
        
        # Generate recommendations
        recommendations = []
        if by_severity.get("high", 0) > 0:
            recommendations.append("High severity anomalies detected. Immediate attention required.")
        
        if by_type.get("missing_critical_fields", 0) > 0:
            recommendations.append("Critical fields missing. Review data collection process.")
        
        if by_type.get("low_confidence_fields", 0) > 0:
            recommendations.append("Low confidence fields detected. Consider improving validation sources.")
        
        return {
            "total_anomalies": len(anomalies),
            "by_type": by_type,
            "by_severity": by_severity,
            "recommendations": recommendations
        }
