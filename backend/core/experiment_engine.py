"""
Experiment engine for A/B testing
"""

from typing import Dict, Any, List
import random
import structlog

logger = structlog.get_logger()


class ExperimentEngine:
    """Engine for managing A/B tests and experiments"""
    
    def select_version(
        self,
        experiment: Dict[str, Any],
        user_id: str
    ) -> int:
        """Select agent version based on experiment traffic split"""
        if experiment.get("status") != "running":
            # Experiment not running, return default version
            return experiment.get("agent_version_ids", [])[0]
        
        traffic_split = experiment.get("traffic_split", {})
        if not traffic_split:
            return experiment.get("agent_version_ids", [])[0]
        
        # Use consistent hashing based on user_id for consistent assignment
        user_hash = hash(user_id) % 100
        cumulative = 0
        
        for version_id_str, percentage in sorted(traffic_split.items()):
            cumulative += percentage
            if user_hash < cumulative:
                return int(version_id_str)
        
        # Fallback to first version
        return experiment.get("agent_version_ids", [])[0]
    
    def analyze_results(
        self,
        experiment_id: int,
        execution_data: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Analyze experiment results"""
        # Group executions by version
        by_version = {}
        for execution in execution_data:
            version_id = execution.get("version_id")
            if version_id not in by_version:
                by_version[version_id] = {
                    "executions": [],
                    "successful": 0,
                    "total": 0,
                    "total_duration": 0,
                    "total_cost": 0
                }
            
            by_version[version_id]["executions"].append(execution)
            by_version[version_id]["total"] += 1
            if execution.get("status") == "completed":
                by_version[version_id]["successful"] += 1
            by_version[version_id]["total_duration"] += execution.get("duration_seconds", 0)
            by_version[version_id]["total_cost"] += execution.get("cost_usd", 0)
        
        # Calculate metrics
        results = {}
        for version_id, data in by_version.items():
            results[version_id] = {
                "executions": data["total"],
                "success_rate": data["successful"] / data["total"] if data["total"] > 0 else 0,
                "avg_duration": data["total_duration"] / data["total"] if data["total"] > 0 else 0,
                "total_cost": data["total_cost"]
            }
        
        # Determine winner based on success metric
        experiment_metric = "completion_rate"  # Would come from experiment config
        winner = max(
            results.items(),
            key=lambda x: x[1].get("success_rate" if experiment_metric == "completion_rate" else "avg_duration", 0)
        )[0]
        
        return {
            "results": results,
            "winner": winner,
            "confidence": self._calculate_confidence(results)
        }
    
    def _calculate_confidence(self, results: Dict[str, Any]) -> float:
        """Calculate statistical confidence"""
        # Simplified confidence calculation
        # In production, use proper statistical tests (t-test, chi-square, etc.)
        if len(results) < 2:
            return 0.0
        
        versions = list(results.values())
        if len(versions) < 2:
            return 0.0
        
        # Simple confidence based on sample size and difference
        sample_size = sum(v["executions"] for v in versions)
        if sample_size < 100:
            return 0.5  # Low confidence with small sample
        
        rate_diff = abs(versions[0]["success_rate"] - versions[1]["success_rate"])
        if rate_diff > 0.1:
            return 0.9  # High confidence with large difference
        elif rate_diff > 0.05:
            return 0.7  # Medium confidence
        else:
            return 0.5  # Low confidence

