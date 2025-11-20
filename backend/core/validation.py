"""
Input validation utilities
"""

from typing import Any, Dict, List
from pydantic import BaseModel, ValidationError, validator
import structlog

logger = structlog.get_logger()


def validate_agent_config(config: Dict[str, Any]) -> tuple[bool, List[str]]:
    """Validate agent configuration"""
    errors = []
    
    # Check required fields
    if "instructions" not in config:
        errors.append("Agent config must include 'instructions'")
    
    # Validate temperature
    if "temperature" in config:
        try:
            temp = float(config["temperature"])
            if not 0 <= temp <= 2:
                errors.append("Temperature must be between 0 and 2")
        except (ValueError, TypeError):
            errors.append("Temperature must be a number")
    
    # Validate max_tokens
    if "max_tokens" in config:
        try:
            tokens = int(config["max_tokens"])
            if tokens < 1 or tokens > 32000:
                errors.append("max_tokens must be between 1 and 32000")
        except (ValueError, TypeError):
            errors.append("max_tokens must be an integer")
    
    return len(errors) == 0, errors


def validate_workflow_steps(steps: List[Dict[str, Any]]) -> tuple[bool, List[str]]:
    """Validate workflow steps"""
    errors = []
    
    if not steps:
        errors.append("Workflow must have at least one step")
        return False, errors
    
    for i, step in enumerate(steps):
        if "type" not in step:
            errors.append(f"Step {i+1} must have a 'type'")
            continue
        
        step_type = step["type"]
        
        if step_type == "llm":
            if "prompt" not in step:
                errors.append(f"Step {i+1} (LLM) must have a 'prompt'")
        elif step_type == "integration":
            if "integration_type" not in step:
                errors.append(f"Step {i+1} (Integration) must have 'integration_type'")
            if "action" not in step:
                errors.append(f"Step {i+1} (Integration) must have an 'action'")
        elif step_type == "condition":
            if "condition" not in step:
                errors.append(f"Step {i+1} (Condition) must have a 'condition'")
    
    return len(errors) == 0, errors


def sanitize_prompt(prompt: str) -> str:
    """Sanitize LLM prompt"""
    # Remove potentially harmful content
    # In production, implement more sophisticated sanitization
    import re
    # Remove excessive whitespace
    prompt = re.sub(r'\s+', ' ', prompt)
    # Limit length
    if len(prompt) > 100000:
        prompt = prompt[:100000] + "... [truncated]"
    return prompt.strip()

