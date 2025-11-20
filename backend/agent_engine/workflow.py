"""
Workflow execution engine
"""

import structlog
from typing import Dict, Any, List, Optional

from agent_engine.llm import LLMClient
from integrations.registry import IntegrationRegistry

logger = structlog.get_logger()


class WorkflowExecutor:
    """Execute workflows"""
    
    def __init__(self):
        self.llm_client = LLMClient()
        self.integration_registry = IntegrationRegistry()
    
    async def execute(
        self,
        workflow: Any,
        input_data: Dict[str, Any],
        context: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Execute a workflow
        
        Args:
            workflow: Workflow model instance
            input_data: Input data
            context: Optional context
        
        Returns:
            Execution result
        """
        logger.info("executing_workflow", workflow_id=workflow.id, workflow_name=workflow.name)
        
        try:
            # Initialize workflow state
            state = {
                **workflow.variables,
                **input_data,
                **(context or {})
            }
            
            step_results = []
            
            # Execute each step
            for step in workflow.steps:
                step_result = await self._execute_step(step, state, workflow)
                step_results.append(step_result)
                
                # Update state with step output
                if step_result.get("success") and step_result.get("output"):
                    state.update(step_result["output"])
            
            # Check conditions
            final_output = self._evaluate_conditions(workflow.conditions, state)
            
            return {
                "success": True,
                "output": final_output,
                "step_results": step_results
            }
            
        except Exception as e:
            logger.error("workflow_execution_failed", workflow_id=workflow.id, error=str(e))
            return {
                "success": False,
                "error": str(e),
                "output": {}
            }
    
    async def _execute_step(
        self,
        step: Dict[str, Any],
        state: Dict[str, Any],
        workflow: Any
    ) -> Dict[str, Any]:
        """Execute a single workflow step"""
        step_type = step.get("type")
        
        if step_type == "llm":
            return await self._execute_llm_step(step, state)
        elif step_type == "integration":
            return await self._execute_integration_step(step, state)
        elif step_type == "condition":
            return await self._execute_condition_step(step, state)
        elif step_type == "transform":
            return await self._execute_transform_step(step, state)
        else:
            return {
                "success": False,
                "error": f"Unknown step type: {step_type}"
            }
    
    async def _execute_llm_step(
        self,
        step: Dict[str, Any],
        state: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute LLM step"""
        prompt_template = step.get("prompt", "")
        prompt = self._render_template(prompt_template, state)
        
        response = await self.llm_client.generate(
            model=step.get("model", "gpt-4-turbo-preview"),
            prompt=prompt,
            temperature=step.get("temperature", 0.7),
            max_tokens=step.get("max_tokens", 2000),
            system_prompt=step.get("system_prompt")
        )
        
        return {
            "success": True,
            "output": {
                step.get("output_key", "result"): response["text"]
            },
            "tokens_used": response.get("tokens_used", 0)
        }
    
    async def _execute_integration_step(
        self,
        step: Dict[str, Any],
        state: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute integration step"""
        integration_type = step.get("integration_type")
        action = step.get("action")
        params = step.get("params", {})
        
        # Render template parameters
        rendered_params = {
            k: self._render_template(str(v), state) if isinstance(v, str) else v
            for k, v in params.items()
        }
        
        integration = self.integration_registry.get(integration_type)
        if not integration:
            return {
                "success": False,
                "error": f"Integration not found: {integration_type}"
            }
        
        result = await integration.execute(action, rendered_params)
        
        return {
            "success": True,
            "output": {
                step.get("output_key", "result"): result
            }
        }
    
    async def _execute_condition_step(
        self,
        step: Dict[str, Any],
        state: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute condition step"""
        condition = step.get("condition", "")
        # Simple condition evaluation (can be enhanced)
        result = eval(condition, {"state": state})
        
        return {
            "success": True,
            "output": {
                step.get("output_key", "condition_result"): result
            }
        }
    
    async def _execute_transform_step(
        self,
        step: Dict[str, Any],
        state: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute data transformation step"""
        transform = step.get("transform", {})
        input_key = step.get("input_key")
        output_key = step.get("output_key", "result")
        
        input_value = state.get(input_key) if input_key else state
        
        # Apply transformation
        if transform.get("type") == "json_parse":
            import json
            result = json.loads(input_value)
        elif transform.get("type") == "json_stringify":
            import json
            result = json.dumps(input_value)
        else:
            result = input_value
        
        return {
            "success": True,
            "output": {output_key: result}
        }
    
    def _render_template(self, template: str, state: Dict[str, Any]) -> str:
        """Render template with state variables"""
        result = template
        for key, value in state.items():
            result = result.replace(f"{{{{{key}}}}}", str(value))
        return result
    
    def _evaluate_conditions(
        self,
        conditions: List[Dict[str, Any]],
        state: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Evaluate workflow conditions"""
        # Simple condition evaluation
        # Can be enhanced with more complex logic
        return state

