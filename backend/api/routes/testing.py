"""
Testing and validation API routes
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Dict, Any, Optional

from core.database import get_db
from models.agent import Agent
from models.workflow import Workflow
from agent_engine.executor import AgentExecutor
from core.validation import validate_agent_config, validate_workflow_steps
from api.routes.auth import get_current_user
from sqlalchemy import select

router = APIRouter()


class TestRequest(BaseModel):
    input_data: Dict[str, Any]
    expected_output: Optional[Dict[str, Any]] = None


@router.post("/agents/{agent_id}/test")
async def test_agent(
    agent_id: int,
    test_data: TestRequest,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Test an agent with sample input"""
    result = await db.execute(
        select(Agent).where(
            Agent.id == agent_id,
            Agent.user_id == current_user["user_id"]
        )
    )
    agent = result.scalar_one_or_none()
    
    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )
    
    # Execute agent
    executor = AgentExecutor()
    execution_result = await executor.execute(agent, test_data.input_data)
    
    # Compare with expected output if provided
    matches_expected = None
    if test_data.expected_output:
        matches_expected = execution_result.get("output") == test_data.expected_output
    
    return {
        "success": execution_result.get("success", False),
        "output": execution_result.get("output", {}),
        "matches_expected": matches_expected,
        "execution_time": execution_result.get("duration", 0)
    }


@router.post("/workflows/{workflow_id}/test")
async def test_workflow(
    workflow_id: int,
    test_data: TestRequest,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Test a workflow with sample input"""
    result = await db.execute(
        select(Workflow).where(
            Workflow.id == workflow_id,
            Workflow.user_id == current_user["user_id"]
        )
    )
    workflow = result.scalar_one_or_none()
    
    if not workflow:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workflow not found"
        )
    
    # Validate workflow steps
    is_valid, errors = validate_workflow_steps(workflow.steps)
    if not is_valid:
        return {
            "success": False,
            "errors": errors,
            "message": "Workflow validation failed"
        }
    
    # Execute workflow
    from agent_engine.workflow import WorkflowExecutor
    executor = WorkflowExecutor()
    execution_result = await executor.execute(workflow, test_data.input_data)
    
    return {
        "success": execution_result.get("success", False),
        "output": execution_result.get("output", {}),
        "step_results": execution_result.get("step_results", []),
        "errors": execution_result.get("error")
    }


@router.post("/validate/agent-config")
async def validate_config(config: Dict[str, Any]):
    """Validate agent configuration"""
    is_valid, errors = validate_agent_config(config)
    return {
        "valid": is_valid,
        "errors": errors
    }


@router.post("/validate/workflow-steps")
async def validate_steps(steps: list):
    """Validate workflow steps"""
    is_valid, errors = validate_workflow_steps(steps)
    return {
        "valid": is_valid,
        "errors": errors
    }

