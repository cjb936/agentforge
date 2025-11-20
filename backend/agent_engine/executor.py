"""
Agent execution engine
"""

import asyncio
import structlog
from typing import Dict, Any, Optional
from datetime import datetime

from core.config import settings
from agent_engine.llm import LLMClient
from agent_engine.workflow import WorkflowExecutor

logger = structlog.get_logger()


class AgentExecutor:
    """Execute AI agents"""
    
    def __init__(self):
        self.llm_client = LLMClient()
        self.workflow_executor = WorkflowExecutor()
    
    async def execute(
        self,
        agent: Any,
        input_data: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Execute an agent with given input
        
        Args:
            agent: Agent model instance
            input_data: Input data for the agent
            context: Optional context data
        
        Returns:
            Execution result with output or error
        """
        logger.info(
            "executing_agent",
            agent_id=agent.id,
            agent_name=agent.name,
            model=agent.model
        )
        
        try:
            # If agent has a workflow, execute workflow
            if agent.workflow_id and agent.workflow:
                result = await self.workflow_executor.execute(
                    agent.workflow,
                    input_data,
                    context
                )
            else:
                # Direct agent execution
                result = await self._execute_direct_agent(agent, input_data, context)
            
            logger.info(
                "agent_execution_completed",
                agent_id=agent.id,
                success=result.get("success", False)
            )
            
            return result
            
        except Exception as e:
            logger.error(
                "agent_execution_failed",
                agent_id=agent.id,
                error=str(e)
            )
            return {
                "success": False,
                "error": str(e),
                "output": {}
            }
    
    async def _execute_direct_agent(
        self,
        agent: Any,
        input_data: Dict[str, Any],
        context: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Execute agent directly without workflow"""
        
        # Build prompt from agent config
        prompt = self._build_prompt(agent, input_data, context)
        
        # Call LLM
        response = await self.llm_client.generate(
            model=agent.model,
            prompt=prompt,
            temperature=float(agent.temperature),
            max_tokens=agent.max_tokens,
        )
        
        # Process response
        output = self._process_response(response, agent.config)
        
        return {
            "success": True,
            "output": output,
            "tokens_used": response.get("tokens_used", 0),
            "cost": response.get("cost", 0)
        }
    
    def _build_prompt(
        self,
        agent: Any,
        input_data: Dict[str, Any],
        context: Optional[Dict[str, Any]]
    ) -> str:
        """Build prompt for agent execution"""
        prompt_parts = []
        
        # Agent description
        if agent.description:
            prompt_parts.append(f"Agent: {agent.description}")
        
        # Context
        if context:
            prompt_parts.append(f"Context: {context}")
        
        # Input data
        prompt_parts.append(f"Input: {input_data}")
        
        # Instructions from config
        if agent.config.get("instructions"):
            prompt_parts.append(f"Instructions: {agent.config['instructions']}")
        
        return "\n\n".join(prompt_parts)
    
    def _process_response(
        self,
        response: Dict[str, Any],
        config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process LLM response"""
        # Extract text output
        output_text = response.get("text", "")
        
        # Try to parse as JSON if configured
        if config.get("output_format") == "json":
            try:
                import json
                return json.loads(output_text)
            except:
                pass
        
        return {"text": output_text, "raw": response}

