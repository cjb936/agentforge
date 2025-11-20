"""
Agent orchestrator for multi-agent workflows
"""

from typing import Dict, Any, List, Optional
import structlog
from datetime import datetime

logger = structlog.get_logger()


class AgentOrchestrator:
    """Orchestrates execution of multiple agents"""
    
    async def execute_sequential(
        self,
        agents: List[Dict[str, Any]],
        initial_input: Dict[str, Any],
        executor
    ) -> Dict[str, Any]:
        """Execute agents sequentially, passing output to next"""
        results = []
        current_input = initial_input
        
        for i, agent_config in enumerate(agents):
            agent_id = agent_config.get("agent_id")
            logger.info("executing_agent_in_chain", agent_id=agent_id, position=i+1)
            
            # Execute agent
            result = await executor.execute_agent(agent_id, current_input)
            
            if not result.get("success"):
                return {
                    "success": False,
                    "error": f"Agent {agent_id} failed",
                    "results": results,
                    "failed_at": i
                }
            
            results.append({
                "agent_id": agent_id,
                "output": result.get("output", {}),
                "status": "completed"
            })
            
            # Pass output to next agent
            current_input = result.get("output", {})
        
        return {
            "success": True,
            "results": results,
            "final_output": current_input
        }
    
    async def execute_parallel(
        self,
        agents: List[Dict[str, Any]],
        input_data: Dict[str, Any],
        executor
    ) -> Dict[str, Any]:
        """Execute agents in parallel"""
        import asyncio
        
        tasks = [
            executor.execute_agent(agent.get("agent_id"), input_data)
            for agent in agents
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        outputs = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                outputs.append({
                    "agent_id": agents[i].get("agent_id"),
                    "status": "failed",
                    "error": str(result)
                })
            else:
                outputs.append({
                    "agent_id": agents[i].get("agent_id"),
                    "status": "completed",
                    "output": result.get("output", {})
                })
        
        return {
            "success": all(not isinstance(r, Exception) for r in results),
            "results": outputs,
            "combined_output": self._combine_outputs(outputs)
        }
    
    async def execute_conditional(
        self,
        agents: List[Dict[str, Any]],
        input_data: Dict[str, Any],
        conditions: List[Dict[str, Any]],
        executor
    ) -> Dict[str, Any]:
        """Execute agents based on conditions"""
        results = []
        current_input = input_data
        
        for i, agent_config in enumerate(agents):
            agent_id = agent_config.get("agent_id")
            condition = conditions[i] if i < len(conditions) else None
            
            # Check condition
            if condition:
                should_execute = self._evaluate_condition(condition, current_input)
                if not should_execute:
                    logger.info("skipping_agent_due_to_condition", agent_id=agent_id)
                    continue
            
            # Execute agent
            result = await executor.execute_agent(agent_id, current_input)
            results.append({
                "agent_id": agent_id,
                "output": result.get("output", {}),
                "status": "completed"
            })
            
            current_input = result.get("output", {})
        
        return {
            "success": True,
            "results": results,
            "final_output": current_input
        }
    
    def _evaluate_condition(
        self,
        condition: Dict[str, Any],
        data: Dict[str, Any]
    ) -> bool:
        """Evaluate a condition"""
        field = condition.get("field")
        operator = condition.get("operator", "==")
        value = condition.get("value")
        
        data_value = data.get(field)
        
        if operator == "==":
            return data_value == value
        elif operator == "!=":
            return data_value != value
        elif operator == ">":
            return data_value > value
        elif operator == "<":
            return data_value < value
        elif operator == "contains":
            return value in str(data_value)
        elif operator == "exists":
            return field in data
        
        return True
    
    def _combine_outputs(self, outputs: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Combine outputs from parallel execution"""
        combined = {}
        for output in outputs:
            if output.get("status") == "completed":
                combined.update(output.get("output", {}))
        return combined

