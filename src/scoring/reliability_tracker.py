"""
Reliability Tracker for self-learning source reliability system.
"""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, Any, Optional, List, Tuple
import statistics

from ..core.database import DatabaseManager
from ..core.enums import DataSource
from ..utils.logger import get_logger


class ReliabilityTracker:
    """
    Self-learning reliability tracker using exponential moving average.
    
    Features:
    - Exponential moving average (alpha=0.3) for gradual learning
    - Persists to database after each update
    - Confidence history tracking
    - Source ranking and analysis
    """
    
    def __init__(self, alpha: float = 0.3):
        self.alpha = alpha  # Learning rate
        self.db_manager = DatabaseManager()
        self.logger = get_logger("reliability_tracker")
        
        # Cache for frequently accessed sources
        self._reliability_cache: Dict[str, float] = {}
        self._cache_ttl = 300  # 5 minutes
        self._last_cache_update: Dict[str, datetime] = {}
    
    async def update_reliability(self, source_name: str, was_accurate: bool, 
                               confidence_score: float) -> float:
        """
        Update source reliability with new validation result.
        
        Args:
            source_name: Name of the data source
            was_accurate: Whether the source's data was accurate
            confidence_score: Confidence score of the validation
            
        Returns:
            Updated reliability score
        """
        try:
            # Get current reliability data
            current_data = await self.db_manager.get_source_reliability(source_name)
            
            if current_data:
                old_reliability = current_data["reliability_score"]
                total_validations = current_data["total_validations"]
                successful_validations = current_data["successful_validations"]
            else:
                old_reliability = 0.5  # Start with neutral score
                total_validations = 0
                successful_validations = 0
            
            # Calculate new reliability using exponential moving average
            current_accuracy = 1.0 if was_accurate else 0.0
            new_reliability = (1 - self.alpha) * old_reliability + self.alpha * current_accuracy
            
            # Update database
            await self.db_manager.update_source_reliability(
                source_name, was_accurate, confidence_score
            )
            
            # Update cache
            self._reliability_cache[source_name] = new_reliability
            self._last_cache_update[source_name] = datetime.utcnow()
            
            self.logger.info(
                f"Updated reliability for {source_name}: {old_reliability:.3f} → {new_reliability:.3f} "
                f"(accuracy: {was_accurate}, confidence: {confidence_score:.3f})"
            )
            
            return new_reliability
            
        except Exception as e:
            self.logger.error(f"Error updating reliability for {source_name}: {e}")
            return 0.5  # Return neutral score on error
    
    async def get_reliability(self, source_name: str) -> float:
        """
        Get current reliability score for a source.
        
        Args:
            source_name: Name of the data source
            
        Returns:
            Reliability score (0-1)
        """
        try:
            # Check cache first
            if (source_name in self._reliability_cache and 
                source_name in self._last_cache_update and
                datetime.utcnow() - self._last_cache_update[source_name] < timedelta(seconds=self._cache_ttl)):
                return self._reliability_cache[source_name]
            
            # Get from database
            source_data = await self.db_manager.get_source_reliability(source_name)
            
            if source_data:
                reliability = source_data["reliability_score"]
            else:
                reliability = 0.5  # Default neutral score for new sources
            
            # Update cache
            self._reliability_cache[source_name] = reliability
            self._last_cache_update[source_name] = datetime.utcnow()
            
            return reliability
            
        except Exception as e:
            self.logger.error(f"Error getting reliability for {source_name}: {e}")
            return 0.5
    
    async def get_weighted_reliability(self, sources: List[DataSource]) -> float:
        """
        Get weighted reliability score for multiple sources.
        
        Args:
            sources: List of data sources
            
        Returns:
            Weighted reliability score
        """
        if not sources:
            return 0.5
        
        reliability_scores = []
        for source in sources:
            score = await self.get_reliability(source.value)
            reliability_scores.append(score)
        
        # Use average of all sources
        return statistics.mean(reliability_scores)
    
    async def get_source_ranking(self) -> List[Dict[str, Any]]:
        """
        Get all sources ranked by reliability.
        
        Returns:
            List of sources with reliability data, sorted by score
        """
        try:
            all_sources = await self.db_manager.get_all_source_reliabilities()
            
            # Sort by reliability score (descending)
            ranked_sources = sorted(
                all_sources, 
                key=lambda x: x["reliability_score"], 
                reverse=True
            )
            
            return ranked_sources
            
        except Exception as e:
            self.logger.error(f"Error getting source ranking: {e}")
            return []
    
    async def get_reliability_trends(self, source_name: str, days: int = 30) -> List[Dict[str, Any]]:
        """
        Get reliability trends for a source over time.
        
        Args:
            source_name: Name of the data source
            days: Number of days to look back
            
        Returns:
            List of reliability data points
        """
        try:
            source_data = await self.db_manager.get_source_reliability(source_name)
            
            if not source_data or not source_data.get("confidence_history"):
                return []
            
            # Filter history to last N days
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            
            trends = []
            for entry in source_data["confidence_history"]:
                entry_date = datetime.fromisoformat(entry["timestamp"])
                if entry_date >= cutoff_date:
                    trends.append({
                        "timestamp": entry["timestamp"],
                        "reliability_score": entry["reliability_score"],
                        "confidence": entry["confidence"],
                        "was_accurate": entry["was_accurate"]
                    })
            
            return trends
            
        except Exception as e:
            self.logger.error(f"Error getting reliability trends for {source_name}: {e}")
            return []
    
    async def get_learning_progress(self) -> Dict[str, Any]:
        """
        Get overall learning progress metrics.
        
        Returns:
            Learning progress data
        """
        try:
            all_sources = await self.db_manager.get_all_source_reliabilities()
            
            if not all_sources:
                return {
                    "total_sources": 0,
                    "average_reliability": 0.5,
                    "learning_velocity": 0.0,
                    "most_improved": None,
                    "most_declined": None
                }
            
            # Calculate metrics
            total_sources = len(all_sources)
            avg_reliability = statistics.mean([s["reliability_score"] for s in all_sources])
            
            # Calculate learning velocity (improvement over time)
            learning_velocities = []
            for source in all_sources:
                if source["total_validations"] > 10:  # Only for sources with enough data
                    trends = await self.get_reliability_trends(source["source_name"], days=7)
                    if len(trends) > 1:
                        # Calculate slope of reliability over time
                        start_score = trends[0]["reliability_score"]
                        end_score = trends[-1]["reliability_score"]
                        velocity = (end_score - start_score) / len(trends)
                        learning_velocities.append({
                            "source": source["source_name"],
                            "velocity": velocity
                        })
            
            # Find most improved and most declined
            if learning_velocities:
                most_improved = max(learning_velocities, key=lambda x: x["velocity"])
                most_declined = min(learning_velocities, key=lambda x: x["velocity"])
            else:
                most_improved = None
                most_declined = None
            
            return {
                "total_sources": total_sources,
                "average_reliability": avg_reliability,
                "learning_velocity": statistics.mean([v["velocity"] for v in learning_velocities]) if learning_velocities else 0.0,
                "most_improved": most_improved,
                "most_declined": most_declined,
                "sources_with_data": len(learning_velocities)
            }
            
        except Exception as e:
            self.logger.error(f"Error getting learning progress: {e}")
            return {
                "total_sources": 0,
                "average_reliability": 0.5,
                "learning_velocity": 0.0,
                "most_improved": None,
                "most_declined": None
            }
    
    async def predict_source_accuracy(self, source_name: str, confidence_threshold: float = 0.7) -> Tuple[bool, float]:
        """
        Predict if a source will be accurate based on historical data.
        
        Args:
            source_name: Name of the data source
            confidence_threshold: Minimum confidence for prediction
            
        Returns:
            Tuple of (will_be_accurate, prediction_confidence)
        """
        try:
            source_data = await self.db_manager.get_source_reliability(source_name)
            
            if not source_data or source_data["total_validations"] < 5:
                return True, 0.5  # Default prediction for new sources
            
            # Use recent trends for prediction
            trends = await self.get_reliability_trends(source_name, days=7)
            
            if len(trends) < 3:
                # Not enough recent data, use overall reliability
                reliability = source_data["reliability_score"]
                return reliability > 0.6, reliability
            
            # Analyze recent trend
            recent_scores = [t["reliability_score"] for t in trends[-5:]]  # Last 5 entries
            trend_slope = statistics.mean(recent_scores[-2:]) - statistics.mean(recent_scores[:2])
            
            # Predict based on current reliability and trend
            current_reliability = source_data["reliability_score"]
            predicted_reliability = current_reliability + (trend_slope * 0.1)  # Small trend adjustment
            
            will_be_accurate = predicted_reliability > 0.6
            prediction_confidence = min(1.0, abs(predicted_reliability - 0.5) * 2)  # Distance from neutral
            
            return will_be_accurate, prediction_confidence
            
        except Exception as e:
            self.logger.error(f"Error predicting accuracy for {source_name}: {e}")
            return True, 0.5
    
    async def get_source_insights(self, source_name: str) -> Dict[str, Any]:
        """
        Get detailed insights for a specific source.
        
        Args:
            source_name: Name of the data source
            
        Returns:
            Source insights dictionary
        """
        try:
            source_data = await self.db_manager.get_source_reliability(source_name)
            
            if not source_data:
                return {
                    "source_name": source_name,
                    "status": "new_source",
                    "reliability_score": 0.5,
                    "total_validations": 0,
                    "success_rate": 0.0,
                    "insights": ["This is a new source with no validation history"]
                }
            
            reliability = source_data["reliability_score"]
            total_validations = source_data["total_validations"]
            success_rate = source_data["successful_validations"] / total_validations if total_validations > 0 else 0
            
            # Generate insights
            insights = []
            
            if reliability > 0.8:
                insights.append("Highly reliable source")
            elif reliability > 0.6:
                insights.append("Moderately reliable source")
            elif reliability > 0.4:
                insights.append("Somewhat unreliable source")
            else:
                insights.append("Unreliable source - consider deprecation")
            
            if total_validations < 10:
                insights.append("Limited validation history - more data needed")
            elif total_validations > 100:
                insights.append("Well-established source with extensive history")
            
            # Trend analysis
            trends = await self.get_reliability_trends(source_name, days=7)
            if len(trends) > 1:
                recent_trend = trends[-1]["reliability_score"] - trends[0]["reliability_score"]
                if recent_trend > 0.1:
                    insights.append("Improving reliability trend")
                elif recent_trend < -0.1:
                    insights.append("Declining reliability trend")
                else:
                    insights.append("Stable reliability trend")
            
            return {
                "source_name": source_name,
                "status": "active" if total_validations > 0 else "new",
                "reliability_score": reliability,
                "total_validations": total_validations,
                "success_rate": success_rate,
                "insights": insights,
                "last_updated": source_data["last_updated"]
            }
            
        except Exception as e:
            self.logger.error(f"Error getting insights for {source_name}: {e}")
            return {
                "source_name": source_name,
                "status": "error",
                "reliability_score": 0.5,
                "total_validations": 0,
                "success_rate": 0.0,
                "insights": [f"Error analyzing source: {str(e)}"]
            }
    
    def clear_cache(self):
        """Clear the reliability cache."""
        self._reliability_cache.clear()
        self._last_cache_update.clear()
        self.logger.info("Reliability cache cleared")
    
    async def bulk_update_reliability(self, updates: List[Tuple[str, bool, float]]) -> Dict[str, float]:
        """
        Update reliability for multiple sources in batch.
        
        Args:
            updates: List of (source_name, was_accurate, confidence_score) tuples
            
        Returns:
            Dictionary of updated reliability scores
        """
        results = {}
        
        for source_name, was_accurate, confidence_score in updates:
            try:
                new_reliability = await self.update_reliability(source_name, was_accurate, confidence_score)
                results[source_name] = new_reliability
            except Exception as e:
                self.logger.error(f"Error in bulk update for {source_name}: {e}")
                results[source_name] = 0.5
        
        return results
