"""
Alpha Evolve v2.0 - System Validation Script
Comprehensive validation and diagnostic report generator
"""

import asyncio
import sys
import os
from datetime import datetime
from typing import Dict, Any, List
import json

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))


class SystemValidator:
    """Validates all components of Alpha Evolve v2.0."""
    
    def __init__(self):
        self.results = {
            "timestamp": datetime.utcnow().isoformat(),
            "version": "2.0.0",
            "validation_results": {},
            "errors": [],
            "warnings": [],
            "summary": {}
        }
    
    async def validate_all(self):
        """Run all validation checks."""
        print("=" * 70)
        print("Alpha Evolve v2.0 - System Validation")
        print("=" * 70)
        print()
        
        # Component validations
        await self.validate_evolve_agent()
        await self.validate_recovery_agent()
        await self.validate_memory_service()
        await self.validate_graph_service()
        await self.validate_llm_explainer()
        await self.validate_free_api_validators()
        await self.validate_fastapi_gateway()
        
        # Generate summary
        self.generate_summary()
        
        # Save report
        self.save_report()
        
        # Display results
        self.display_results()
        
        return self.results
    
    async def validate_evolve_agent(self):
        """Validate EvolveAgent."""
        print("[1/7] Validating EvolveAgent...")
        
        try:
            from src.agents.evolve_agent import EvolveAgent, EvolveStrategy
            
            agent = EvolveAgent(data_dir="./data/validation_test")
            
            # Check initialization
            checks = {
                "initialization": agent.agent_type == "evolve_agent",
                "strategy_loaded": isinstance(agent.current_strategy, EvolveStrategy),
                "cycle_count": agent.cycle_count == 0,
                "baseline_accuracy": 0 < agent.baseline_accuracy < 1,
                "target_accuracy": agent.target_accuracy > agent.baseline_accuracy
            }
            
            # Test strategy retrieval
            strategy = agent.get_strategy()
            checks["strategy_retrieval"] = isinstance(strategy, dict)
            
            # Test performance trend
            trend = agent.get_performance_trend()
            checks["performance_trend"] = "trend" in trend
            
            self.results["validation_results"]["evolve_agent"] = {
                "status": "PASSED" if all(checks.values()) else "FAILED",
                "checks": checks,
                "details": {
                    "agent_type": agent.agent_type,
                    "baseline_accuracy": agent.baseline_accuracy,
                    "target_accuracy": agent.target_accuracy
                }
            }
            
            print(f"  ✅ EvolveAgent: {'PASSED' if all(checks.values()) else 'FAILED'}")
            
        except Exception as e:
            self.results["validation_results"]["evolve_agent"] = {
                "status": "ERROR",
                "error": str(e)
            }
            self.results["errors"].append(f"EvolveAgent: {str(e)}")
            print(f"  ❌ EvolveAgent: ERROR - {str(e)}")
    
    async def validate_recovery_agent(self):
        """Validate RecoveryAgent."""
        print("[2/7] Validating RecoveryAgent...")
        
        try:
            from src.agents.recovery_agent import RecoveryAgent
            
            agent = RecoveryAgent(max_retry_attempts=3)
            
            checks = {
                "initialization": agent.agent_type == "recovery_agent",
                "max_retries": agent.max_retry_attempts == 3,
                "stats_initialized": agent.recovery_stats["total_failures"] == 0,
                "circuit_breakers": isinstance(agent.circuit_breakers, dict)
            }
            
            # Test stats retrieval
            stats = agent.get_recovery_stats()
            checks["stats_retrieval"] = isinstance(stats, dict)
            
            # Test health status
            health = agent.get_health_status()
            checks["health_check"] = "status" in health
            
            self.results["validation_results"]["recovery_agent"] = {
                "status": "PASSED" if all(checks.values()) else "FAILED",
                "checks": checks,
                "details": {
                    "max_retry_attempts": agent.max_retry_attempts,
                    "health_status": health.get("status")
                }
            }
            
            print(f"  ✅ RecoveryAgent: {'PASSED' if all(checks.values()) else 'FAILED'}")
            
        except Exception as e:
            self.results["validation_results"]["recovery_agent"] = {
                "status": "ERROR",
                "error": str(e)
            }
            self.results["errors"].append(f"RecoveryAgent: {str(e)}")
            print(f"  ❌ RecoveryAgent: ERROR - {str(e)}")
    
    async def validate_memory_service(self):
        """Validate MemoryService."""
        print("[3/7] Validating MemoryService...")
        
        try:
            from src.services.memory_service import MemoryService
            
            service = MemoryService(persist_directory="./data/validation_chroma")
            
            # Check stats
            stats = service.get_memory_stats()
            
            checks = {
                "initialization": service is not None,
                "stats_available": isinstance(stats, dict),
                "mode": "mode" in stats
            }
            
            # Test store and recall (if ChromaDB available)
            if stats.get("chroma_available"):
                test_provider = {"id": "test_001", "name": "Test Provider"}
                test_results = {"confidence": 0.85}
                
                await service.store_validation_memory(
                    "test_001", test_provider, test_results
                )
                
                similar = await service.recall_similar_providers(test_provider, top_k=1)
                checks["store_recall"] = isinstance(similar, list)
            else:
                self.results["warnings"].append(
                    "ChromaDB not available - running in fallback mode"
                )
            
            self.results["validation_results"]["memory_service"] = {
                "status": "PASSED" if all(checks.values()) else "WARNING",
                "checks": checks,
                "details": stats
            }
            
            print(f"  ✅ MemoryService: {'PASSED' if all(checks.values()) else 'WARNING'}")
            
        except Exception as e:
            self.results["validation_results"]["memory_service"] = {
                "status": "ERROR",
                "error": str(e)
            }
            self.results["errors"].append(f"MemoryService: {str(e)}")
            print(f"  ❌ MemoryService: ERROR - {str(e)}")
    
    async def validate_graph_service(self):
        """Validate GraphService."""
        print("[4/7] Validating GraphService...")
        
        try:
            from src.services.graph_service import GraphService
            
            service = GraphService()
            
            # Test adding provider
            test_provider = {
                "id": "test_001",
                "name": "Test Provider",
                "specialty": "Family Medicine",
                "hospital_affiliation": "Test Hospital",
                "state": "CA"
            }
            
            await service.add_provider("test_001", test_provider)
            
            # Get stats
            stats = service.get_graph_stats()
            
            checks = {
                "initialization": service is not None,
                "stats_available": isinstance(stats, dict),
                "mode": "mode" in stats
            }
            
            if stats.get("mode") == "networkx":
                checks["graph_populated"] = stats.get("total_nodes", 0) > 0
            
            self.results["validation_results"]["graph_service"] = {
                "status": "PASSED" if all(checks.values()) else "WARNING",
                "checks": checks,
                "details": stats
            }
            
            print(f"  ✅ GraphService: {'PASSED' if all(checks.values()) else 'WARNING'}")
            
        except Exception as e:
            self.results["validation_results"]["graph_service"] = {
                "status": "ERROR",
                "error": str(e)
            }
            self.results["errors"].append(f"GraphService: {str(e)}")
            print(f"  ❌ GraphService: ERROR - {str(e)}")
    
    async def validate_llm_explainer(self):
        """Validate LLMExplainer."""
        print("[5/7] Validating LLMExplainer...")
        
        try:
            from src.services.llm_explainer import LLMExplainer
            
            explainer = LLMExplainer()
            
            # Get status
            status = explainer.get_status()
            
            checks = {
                "initialization": explainer is not None,
                "status_available": isinstance(status, dict),
                "mode": "mode" in status
            }
            
            # Test fallback explanation
            test_provider = {"name": "Test Provider"}
            test_results = {"overall_confidence": 0.75, "anomalies": []}
            
            explanation = await explainer.explain_validation_result(
                test_provider, test_results
            )
            checks["explanation_generated"] = isinstance(explanation, str) and len(explanation) > 0
            
            if not status.get("ollama_available"):
                self.results["warnings"].append(
                    "Ollama not available - using fallback explanations. "
                    "Install Ollama and run 'ollama pull llama3' for full AI copilot features."
                )
            
            self.results["validation_results"]["llm_explainer"] = {
                "status": "PASSED" if all(checks.values()) else "WARNING",
                "checks": checks,
                "details": status
            }
            
            print(f"  ✅ LLMExplainer: {'PASSED' if all(checks.values()) else 'WARNING'}")
            
        except Exception as e:
            self.results["validation_results"]["llm_explainer"] = {
                "status": "ERROR",
                "error": str(e)
            }
            self.results["errors"].append(f"LLMExplainer: {str(e)}")
            print(f"  ❌ LLMExplainer: ERROR - {str(e)}")
    
    async def validate_free_api_validators(self):
        """Validate FreeAPIValidators."""
        print("[6/7] Validating FreeAPIValidators...")
        
        try:
            from src.services.free_api_validators import FreeAPIValidators
            
            validators = FreeAPIValidators()
            
            # Get status
            status = validators.get_status()
            
            checks = {
                "initialization": validators is not None,
                "status_available": isinstance(status, dict),
                "all_free": status.get("all_free") == True,
                "no_api_keys": status.get("no_api_keys_required") == True
            }
            
            # Test phone validation
            phone_result = await validators.validate_phone("5551234567")
            checks["phone_validation"] = "is_valid" in phone_result
            
            # Test email validation
            email_result = await validators.validate_email("test@example.com")
            checks["email_validation"] = "is_valid" in email_result
            
            self.results["validation_results"]["free_api_validators"] = {
                "status": "PASSED" if all(checks.values()) else "WARNING",
                "checks": checks,
                "details": status
            }
            
            print(f"  ✅ FreeAPIValidators: {'PASSED' if all(checks.values()) else 'WARNING'}")
            
        except Exception as e:
            self.results["validation_results"]["free_api_validators"] = {
                "status": "ERROR",
                "error": str(e)
            }
            self.results["errors"].append(f"FreeAPIValidators: {str(e)}")
            print(f"  ❌ FreeAPIValidators: ERROR - {str(e)}")
    
    async def validate_fastapi_gateway(self):
        """Validate FastAPI Gateway (import check only)."""
        print("[7/7] Validating FastAPI Gateway...")
        
        try:
            from src.api.fastapi_gateway import app
            
            checks = {
                "import_successful": app is not None,
                "app_type": str(type(app).__name__) == "FastAPI"
            }
            
            self.results["validation_results"]["fastapi_gateway"] = {
                "status": "PASSED" if all(checks.values()) else "FAILED",
                "checks": checks,
                "details": {
                    "note": "Full API testing requires running server"
                }
            }
            
            print(f"  ✅ FastAPI Gateway: {'PASSED' if all(checks.values()) else 'FAILED'}")
            
        except Exception as e:
            self.results["validation_results"]["fastapi_gateway"] = {
                "status": "ERROR",
                "error": str(e)
            }
            self.results["errors"].append(f"FastAPI Gateway: {str(e)}")
            print(f"  ❌ FastAPI Gateway: ERROR - {str(e)}")
    
    def generate_summary(self):
        """Generate validation summary."""
        results = self.results["validation_results"]
        
        passed = sum(1 for r in results.values() if r["status"] == "PASSED")
        warnings = sum(1 for r in results.values() if r["status"] == "WARNING")
        failed = sum(1 for r in results.values() if r["status"] == "FAILED")
        errors = sum(1 for r in results.values() if r["status"] == "ERROR")
        
        total = len(results)
        
        self.results["summary"] = {
            "total_components": total,
            "passed": passed,
            "warnings": warnings,
            "failed": failed,
            "errors": errors,
            "success_rate": (passed / total * 100) if total > 0 else 0,
            "overall_status": "HEALTHY" if errors == 0 and failed == 0 else "DEGRADED"
        }
    
    def save_report(self):
        """Save validation report to file."""
        report_path = "./data/validation_report.json"
        
        os.makedirs("./data", exist_ok=True)
        
        with open(report_path, "w") as f:
            json.dump(self.results, f, indent=2)
        
        print()
        print(f"Report saved to: {report_path}")
    
    def display_results(self):
        """Display validation results."""
        print()
        print("=" * 70)
        print("VALIDATION SUMMARY")
        print("=" * 70)
        
        summary = self.results["summary"]
        
        print(f"\nTotal Components:  {summary['total_components']}")
        print(f"[OK] Passed:       {summary['passed']}")
        print(f"[WARN] Warnings:   {summary['warnings']}")
        print(f"[FAIL] Failed:     {summary['failed']}")
        print(f"[ERR] Errors:      {summary['errors']}")
        print(f"\nSuccess Rate:     {summary['success_rate']:.1f}%")
        print(f"Overall Status:   {summary['overall_status']}")
        
        if self.results["errors"]:
            print("\n[ERRORS]:")
            for error in self.results["errors"]:
                print(f"  - {error}")
        
        if self.results["warnings"]:
            print("\n[WARNINGS]:")
            for warning in self.results["warnings"]:
                print(f"  - {warning}")
        
        print()
        print("=" * 70)
        
        if summary["overall_status"] == "HEALTHY":
            print("[OK] Alpha Evolve v2.0 operational - all systems verified!")
        else:
            print("[WARN] Alpha Evolve v2.0 partially operational - check errors above.")
        
        print("=" * 70)
        print()


async def main():
    """Main validation function."""
    validator = SystemValidator()
    results = await validator.validate_all()
    
    # Return exit code
    summary = results["summary"]
    if summary["errors"] > 0 or summary["failed"] > 0:
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == "__main__":
    asyncio.run(main())

