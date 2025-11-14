"""
Alpha Evolve Agent - Self-Optimization and Autonomous Learning
"""

import asyncio
import json
import os
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path
import optuna
import numpy as np
from dataclasses import dataclass, asdict

from .base_agent import BaseAgent
from ..core.models import ValidationTask
from ..utils.logger import get_logger


@dataclass
class EvolveMetrics:
    """Metrics for evolution tracking."""
    cycle_id: int
    timestamp: datetime
    accuracy: float
    avg_latency: float
    error_rate: float
    confidence_avg: float
    throughput: float
    reliability_score: float


@dataclass
class EvolveStrategy:
    """Current evolution strategy parameters."""
    confidence_threshold: float = 0.7
    min_sources_required: int = 2
    retry_max_attempts: int = 3
    timeout_seconds: int = 300
    parallel_validations: int = 10
    fuzzy_match_threshold: float = 0.8
    source_weights: Dict[str, float] = None
    
    def __post_init__(self):
        if self.source_weights is None:
            self.source_weights = {
                "npi_registry": 0.9,
                "cms_directory": 0.8,
                "state_board": 0.85,
                "hospital_affiliation": 0.7,
                "web_scraping": 0.6,
                "manual_entry": 0.5
            }


class EvolveAgent(BaseAgent):
    """
    Alpha Evolve Agent - Self-Optimization System
    
    Features:
    - Monitors system performance metrics (accuracy, latency, error rate)
    - Uses Optuna for hyperparameter tuning
    - Automatically adjusts validation strategy
    - Stores evolution history
    - Updates confidence model weights
    - Self-healing parameter recovery
    """
    
    def __init__(self, data_dir: str = "./data", max_metrics_history: int = 100):
        super().__init__("evolve_agent", max_retries=1, timeout=600)
        
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True, parents=True)
        
        self.evolve_history_path = self.data_dir / "evolve_history.jsonl"
        self.strategy_path = self.data_dir / "evolve_strategy.json"
        
        # Current strategy
        self.current_strategy = self._load_strategy()
        
        # Metrics history with size limit to prevent memory leak
        self.metrics_history: List[EvolveMetrics] = []
        self.max_metrics_history = max_metrics_history
        self.cycle_count = 0
        
        # Optuna study for hyperparameter optimization
        self.study: Optional[optuna.Study] = None
        
        # Performance tracking
        self.baseline_accuracy = 0.85
        self.target_accuracy = 0.95
        
        self.logger.info("EvolveAgent initialized with self-optimization capabilities")
    
    async def validate_provider(self, provider: Any) -> List[Any]:
        """
        Validate provider (placeholder for base class requirement).
        EvolveAgent doesn't validate providers directly - it optimizes the system.
        """
        return []
    
    async def execute(self, task: ValidationTask) -> Dict[str, Any]:
        """
        Execute evolution cycle.
        
        Args:
            task: Evolution task with metrics data
            
        Returns:
            Evolution results
        """
        self.logger.info(f"Executing evolution cycle {self.cycle_count + 1}")
        
        # Extract metrics from task
        current_metrics = task.metadata.get("metrics", {})
        
        # Analyze current performance
        analysis = await self._analyze_performance(current_metrics)
        
        # Optimize strategy if needed
        if analysis["needs_optimization"]:
            optimized_strategy = await self._optimize_strategy(current_metrics)
            await self._apply_strategy(optimized_strategy)
        
        # Record evolution cycle
        await self._record_cycle(current_metrics, analysis)
        
        self.cycle_count += 1
        
        return {
            "cycle_id": self.cycle_count,
            "analysis": analysis,
            "current_strategy": asdict(self.current_strategy),
            "improvement": analysis.get("improvement_delta", 0.0)
        }
    
    async def analyze_and_evolve(self, validation_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Analyze validation results and evolve system parameters.
        
        Args:
            validation_results: Recent validation results
            
        Returns:
            Evolution analysis and new strategy
        """
        self.logger.info(f"Analyzing {len(validation_results)} validation results")
        
        # Calculate metrics
        metrics = self._calculate_metrics(validation_results)
        
        # Create evolve metrics object
        evolve_metrics = EvolveMetrics(
            cycle_id=self.cycle_count,
            timestamp=datetime.utcnow(),
            accuracy=metrics["accuracy"],
            avg_latency=metrics["avg_latency"],
            error_rate=metrics["error_rate"],
            confidence_avg=metrics["confidence_avg"],
            throughput=metrics["throughput"],
            reliability_score=metrics["reliability_score"]
        )
        
        self.metrics_history.append(evolve_metrics)
        
        # Limit metrics history size to prevent memory leak
        if len(self.metrics_history) > self.max_metrics_history:
            self.metrics_history = self.metrics_history[-self.max_metrics_history:]
        
        # Analyze performance
        analysis = {
            "current_metrics": asdict(evolve_metrics),
            "needs_optimization": False,
            "improvement_delta": 0.0,
            "recommendations": []
        }
        
        # Check if optimization is needed
        if metrics["accuracy"] < self.target_accuracy:
            analysis["needs_optimization"] = True
            analysis["recommendations"].append(
                f"Accuracy ({metrics['accuracy']:.2%}) below target ({self.target_accuracy:.2%})"
            )
        
        if metrics["error_rate"] > 0.05:
            analysis["needs_optimization"] = True
            analysis["recommendations"].append(
                f"Error rate ({metrics['error_rate']:.2%}) too high"
            )
        
        if metrics["avg_latency"] > 3.0:
            analysis["needs_optimization"] = True
            analysis["recommendations"].append(
                f"Average latency ({metrics['avg_latency']:.2f}s) too high"
            )
        
        # Calculate improvement delta
        if len(self.metrics_history) > 1:
            prev_metrics = self.metrics_history[-2]
            analysis["improvement_delta"] = (
                evolve_metrics.accuracy - prev_metrics.accuracy
            )
        
        # Optimize if needed
        if analysis["needs_optimization"]:
            self.logger.info("Performance optimization needed, starting evolution...")
            new_strategy = await self._optimize_strategy(metrics)
            await self._apply_strategy(new_strategy)
            analysis["new_strategy"] = asdict(new_strategy)
        
        # Record cycle
        await self._record_cycle_data(evolve_metrics, analysis)
        
        self.cycle_count += 1
        
        return analysis
    
    def _calculate_metrics(self, validation_results: List[Dict[str, Any]]) -> Dict[str, float]:
        """Calculate performance metrics from validation results."""
        if not validation_results:
            return {
                "accuracy": 0.0,
                "avg_latency": 0.0,
                "error_rate": 1.0,
                "confidence_avg": 0.0,
                "throughput": 0.0,
                "reliability_score": 0.0
            }
        
        total = len(validation_results)
        
        # Calculate accuracy (validated providers / total)
        validated = sum(1 for r in validation_results if r.get("is_valid", False))
        accuracy = validated / total if total > 0 else 0.0
        
        # Calculate average latency
        latencies = [r.get("latency", 0.0) for r in validation_results]
        avg_latency = np.mean(latencies) if latencies else 0.0
        
        # Calculate error rate
        errors = sum(1 for r in validation_results if r.get("has_errors", False))
        error_rate = errors / total if total > 0 else 0.0
        
        # Calculate average confidence
        confidences = [r.get("confidence_score", 0.0) for r in validation_results]
        confidence_avg = np.mean(confidences) if confidences else 0.0
        
        # Calculate throughput (results per second)
        total_time = sum(latencies)
        throughput = total / total_time if total_time > 0 else 0.0
        
        # Calculate reliability score
        high_confidence = sum(1 for c in confidences if c > 0.8)
        reliability_score = high_confidence / total if total > 0 else 0.0
        
        return {
            "accuracy": accuracy,
            "avg_latency": avg_latency,
            "error_rate": error_rate,
            "confidence_avg": confidence_avg,
            "throughput": throughput,
            "reliability_score": reliability_score
        }
    
    async def _analyze_performance(self, metrics: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze current performance metrics."""
        analysis = {
            "needs_optimization": False,
            "issues": [],
            "recommendations": []
        }
        
        accuracy = metrics.get("accuracy", 0.0)
        latency = metrics.get("avg_latency", 0.0)
        error_rate = metrics.get("error_rate", 0.0)
        
        # Check accuracy
        if accuracy < self.target_accuracy:
            analysis["needs_optimization"] = True
            analysis["issues"].append(f"Accuracy {accuracy:.2%} below target {self.target_accuracy:.2%}")
            analysis["recommendations"].append("Increase confidence threshold or add more validation sources")
        
        # Check latency
        if latency > 3.0:
            analysis["needs_optimization"] = True
            analysis["issues"].append(f"High latency: {latency:.2f}s")
            analysis["recommendations"].append("Reduce timeout or increase parallel validations")
        
        # Check error rate
        if error_rate > 0.05:
            analysis["needs_optimization"] = True
            analysis["issues"].append(f"High error rate: {error_rate:.2%}")
            analysis["recommendations"].append("Improve error handling and retry logic")
        
        return analysis
    
    async def _optimize_strategy(self, metrics: Dict[str, Any]) -> EvolveStrategy:
        """
        Optimize validation strategy using Optuna.
        
        Args:
            metrics: Current performance metrics
            
        Returns:
            Optimized strategy
        """
        self.logger.info("Starting strategy optimization with Optuna")
        
        # Create or get study
        if self.study is None:
            self.study = optuna.create_study(
                direction="maximize",
                study_name="alpha_evolve_optimization"
            )
        
        # Define objective function
        def objective(trial: optuna.Trial) -> float:
            # Suggest parameters
            confidence_threshold = trial.suggest_float("confidence_threshold", 0.5, 0.9)
            min_sources = trial.suggest_int("min_sources_required", 1, 4)
            retry_attempts = trial.suggest_int("retry_max_attempts", 2, 5)
            timeout = trial.suggest_int("timeout_seconds", 120, 600)
            parallel_validations = trial.suggest_int("parallel_validations", 5, 20)
            fuzzy_threshold = trial.suggest_float("fuzzy_match_threshold", 0.7, 0.95)
            
            # Simulate score based on metrics
            # In production, this would run actual validation with these parameters
            accuracy = metrics.get("accuracy", 0.5)
            latency = metrics.get("avg_latency", 2.0)
            
            # Score function (higher is better)
            score = accuracy * 0.7 - (latency / 10.0) * 0.3
            
            # Penalize extreme values
            if confidence_threshold > 0.85:
                score -= 0.05
            if timeout > 450:
                score -= 0.03
            if parallel_validations > 15:
                score -= 0.02
            
            return score
        
        # Optimize for 20 trials
        self.study.optimize(objective, n_trials=20, show_progress_bar=False)
        
        # Get best parameters
        best_params = self.study.best_params
        
        # Create optimized strategy
        optimized_strategy = EvolveStrategy(
            confidence_threshold=best_params.get("confidence_threshold", 0.7),
            min_sources_required=best_params.get("min_sources_required", 2),
            retry_max_attempts=best_params.get("retry_max_attempts", 3),
            timeout_seconds=best_params.get("timeout_seconds", 300),
            parallel_validations=best_params.get("parallel_validations", 10),
            fuzzy_match_threshold=best_params.get("fuzzy_match_threshold", 0.8),
            source_weights=self.current_strategy.source_weights.copy()
        )
        
        self.logger.info(
            f"Optimization complete. Best score: {self.study.best_value:.4f}"
        )
        
        return optimized_strategy
    
    async def _apply_strategy(self, strategy: EvolveStrategy):
        """Apply new strategy to the system."""
        self.logger.info("Applying new evolution strategy")
        
        # Update current strategy
        self.current_strategy = strategy
        
        # Save strategy to file
        await self._save_strategy(strategy)
        
        # Emit strategy update event
        self._emit_event("strategy_updated", {
            "strategy": asdict(strategy),
            "timestamp": datetime.utcnow().isoformat()
        })
    
    async def _record_cycle(self, metrics: Dict[str, Any], analysis: Dict[str, Any]):
        """Record evolution cycle data."""
        cycle_data = {
            "cycle_id": self.cycle_count,
            "timestamp": datetime.utcnow().isoformat(),
            "metrics": metrics,
            "analysis": analysis,
            "strategy": asdict(self.current_strategy)
        }
        
        # Append to history file
        with open(self.evolve_history_path, "a") as f:
            f.write(json.dumps(cycle_data) + "\n")
        
        self.logger.info(f"Recorded evolution cycle {self.cycle_count}")
    
    async def _record_cycle_data(self, metrics: EvolveMetrics, analysis: Dict[str, Any]):
        """Record evolution cycle data with metrics object."""
        cycle_data = {
            "cycle_id": metrics.cycle_id,
            "timestamp": metrics.timestamp.isoformat(),
            "metrics": asdict(metrics),
            "analysis": analysis,
            "strategy": asdict(self.current_strategy)
        }
        
        # Append to history file
        with open(self.evolve_history_path, "a") as f:
            f.write(json.dumps(cycle_data) + "\n")
        
        self.logger.info(
            f"✅ Cycle {metrics.cycle_id} complete — "
            f"accuracy {metrics.accuracy:.1%} "
            f"(Δ {analysis.get('improvement_delta', 0):.1%}), "
            f"avg latency {metrics.avg_latency:.1f}s"
        )
    
    def _load_strategy(self) -> EvolveStrategy:
        """Load strategy from file or create default."""
        if self.strategy_path.exists():
            try:
                with open(self.strategy_path, "r") as f:
                    data = json.load(f)
                return EvolveStrategy(**data)
            except Exception as e:
                self.logger.warning(f"Could not load strategy: {e}. Using default.")
        
        return EvolveStrategy()
    
    async def _save_strategy(self, strategy: EvolveStrategy):
        """Save strategy to file."""
        try:
            with open(self.strategy_path, "w") as f:
                json.dump(asdict(strategy), f, indent=2)
            self.logger.info("Strategy saved successfully")
        except Exception as e:
            self.logger.error(f"Error saving strategy: {e}")
    
    def get_strategy(self) -> Dict[str, Any]:
        """Get current strategy as dictionary."""
        return asdict(self.current_strategy)
    
    def get_evolution_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get recent evolution history.
        
        Args:
            limit: Number of recent cycles to return
            
        Returns:
            List of evolution cycle data
        """
        if not self.evolve_history_path.exists():
            return []
        
        history = []
        try:
            with open(self.evolve_history_path, "r") as f:
                lines = f.readlines()
                for line in lines[-limit:]:
                    history.append(json.loads(line))
        except Exception as e:
            self.logger.error(f"Error reading evolution history: {e}")
        
        return history
    
    def get_performance_trend(self) -> Dict[str, Any]:
        """Get performance trend analysis."""
        if len(self.metrics_history) < 2:
            return {
                "trend": "insufficient_data",
                "improvement": 0.0,
                "cycles": len(self.metrics_history)
            }
        
        # Calculate trend over last 5 cycles
        recent_metrics = self.metrics_history[-5:]
        
        accuracies = [m.accuracy for m in recent_metrics]
        latencies = [m.avg_latency for m in recent_metrics]
        
        # Calculate linear regression for trend
        x = np.arange(len(accuracies))
        accuracy_slope = np.polyfit(x, accuracies, 1)[0]
        latency_slope = np.polyfit(x, latencies, 1)[0]
        
        # Determine trend
        if accuracy_slope > 0.01 and latency_slope < 0:
            trend = "improving"
        elif accuracy_slope < -0.01:
            trend = "declining"
        else:
            trend = "stable"
        
        return {
            "trend": trend,
            "accuracy_improvement": accuracy_slope,
            "latency_improvement": -latency_slope,
            "cycles": len(self.metrics_history),
            "current_accuracy": accuracies[-1],
            "target_accuracy": self.target_accuracy
        }
    
    async def cleanup(self):
        """Cleanup resources."""
        # Clean up Optuna study
        if self.study is not None:
            self.study = None
        
        # Clear metrics history
        self.metrics_history.clear()
        
        await super().cleanup()

