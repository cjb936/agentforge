"""
Agent performance optimization suggestions
"""

from typing import Dict, Any, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, Integer, Float
from datetime import datetime, timedelta
import structlog

from models.agent import Agent, AgentExecution

logger = structlog.get_logger()


class AgentOptimizer:
    """Analyze agents and provide optimization suggestions"""
    
    async def analyze_agent(
        self,
        agent_id: int,
        db: AsyncSession,
        days: int = 30
    ) -> Dict[str, Any]:
        """Analyze agent performance and provide suggestions"""
        since = datetime.utcnow() - timedelta(days=days)
        
        # Get agent
        result = await db.execute(
            select(Agent).where(Agent.id == agent_id)
        )
        agent = result.scalar_one_or_none()
        
        if not agent:
            return {"error": "Agent not found"}
        
        # Get execution stats
        exec_result = await db.execute(
            select(
                func.count(AgentExecution.id).label("total"),
                func.sum(func.cast(AgentExecution.status == "completed", Integer)).label("successful"),
                func.avg(AgentExecution.duration_seconds).label("avg_duration"),
                func.avg(func.cast(AgentExecution.cost_usd, Float)).label("avg_cost")
            ).where(
                AgentExecution.agent_id == agent_id,
                AgentExecution.started_at >= since
            )
        )
        stats = exec_result.first()
        
        suggestions = []
        
        # Analyze and generate suggestions
        if stats and stats.total > 0:
            success_rate = (stats.successful or 0) / stats.total * 100
            
            # Low success rate
            if success_rate < 80:
                suggestions.append({
                    "type": "warning",
                    "category": "reliability",
                    "title": "Low Success Rate",
                    "message": f"Success rate is {success_rate:.1f}%. Consider reviewing error logs and improving error handling.",
                    "priority": "high"
                })
            
            # High average duration
            if stats.avg_duration and stats.avg_duration > 30:
                suggestions.append({
                    "type": "info",
                    "category": "performance",
                    "title": "Slow Execution",
                    "message": f"Average execution time is {stats.avg_duration:.1f}s. Consider optimizing prompts or using faster models.",
                    "priority": "medium"
                })
            
            # High cost
            if stats.avg_cost and stats.avg_cost > 0.10:
                suggestions.append({
                    "type": "info",
                    "category": "cost",
                    "title": "High Cost per Execution",
                    "message": f"Average cost is ${stats.avg_cost:.4f}. Consider using cheaper models or optimizing token usage.",
                    "priority": "medium"
                })
        
        # Model suggestions
        if agent.model.startswith("gpt-4"):
            suggestions.append({
                "type": "suggestion",
                "category": "cost",
                "title": "Consider GPT-3.5 for Simple Tasks",
                "message": "GPT-4 is more expensive. For simpler tasks, GPT-3.5-turbo may be sufficient and 10x cheaper.",
                "priority": "low"
            })
        
        # Temperature suggestions
        if float(agent.temperature) > 0.9:
            suggestions.append({
                "type": "suggestion",
                "category": "consistency",
                "title": "High Temperature",
                "message": "High temperature (>{agent.temperature}) increases randomness. Lower values (0.3-0.7) provide more consistent results.",
                "priority": "low"
            })
        
        # No executions
        if not stats or stats.total == 0:
            suggestions.append({
                "type": "info",
                "category": "usage",
                "title": "No Recent Executions",
                "message": "This agent hasn't been executed recently. Consider scheduling it or checking triggers.",
                "priority": "low"
            })
        
        return {
            "agent_id": agent_id,
            "agent_name": agent.name,
            "analysis_period_days": days,
            "stats": {
                "total_executions": stats.total if stats else 0,
                "success_rate": (stats.successful or 0) / stats.total * 100 if stats and stats.total > 0 else 0,
                "avg_duration_seconds": float(stats.avg_duration) if stats and stats.avg_duration else 0,
                "avg_cost": float(stats.avg_cost) if stats and stats.avg_cost else 0
            },
            "suggestions": suggestions,
            "suggestion_count": len(suggestions)
        }
    
    async def get_optimization_recommendations(
        self,
        agent_id: int,
        db: AsyncSession
    ) -> List[Dict[str, Any]]:
        """Get specific optimization recommendations"""
        analysis = await self.analyze_agent(agent_id, db)
        
        recommendations = []
        
        for suggestion in analysis.get("suggestions", []):
            if suggestion["priority"] in ["high", "medium"]:
                recommendations.append({
                    "action": self._get_action_for_suggestion(suggestion),
                    "impact": suggestion["priority"],
                    "category": suggestion["category"],
                    "description": suggestion["message"]
                })
        
        return recommendations
    
    def _get_action_for_suggestion(self, suggestion: Dict[str, Any]) -> str:
        """Get actionable recommendation based on suggestion"""
        category = suggestion.get("category")
        
        if category == "reliability":
            return "Review error logs and add error handling"
        elif category == "performance":
            return "Optimize prompts or switch to faster model"
        elif category == "cost":
            return "Consider using cheaper model or optimizing tokens"
        elif category == "consistency":
            return "Adjust temperature parameter"
        else:
            return "Review agent configuration"

