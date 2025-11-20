"""
Workflow management API routes
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from core.database import get_db
from models.workflow import Workflow, WorkflowExecution
from api.routes.auth import get_current_user

router = APIRouter()


class WorkflowCreate(BaseModel):
    name: str
    description: Optional[str] = None
    steps: List[dict]
    variables: dict = {}
    conditions: List[dict] = []


class WorkflowResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    status: str
    is_active: bool
    execution_count: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


@router.post("/", response_model=WorkflowResponse, status_code=status.HTTP_201_CREATED)
async def create_workflow(
    workflow_data: WorkflowCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Create a new workflow"""
    workflow = Workflow(
        name=workflow_data.name,
        description=workflow_data.description,
        user_id=current_user["user_id"],
        steps=workflow_data.steps,
        variables=workflow_data.variables,
        conditions=workflow_data.conditions,
    )
    db.add(workflow)
    await db.commit()
    await db.refresh(workflow)
    return workflow


@router.get("/", response_model=List[WorkflowResponse])
async def list_workflows(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """List all workflows for the current user"""
    from sqlalchemy import select
    
    query = select(Workflow).where(
        Workflow.user_id == current_user["user_id"]
    ).offset(skip).limit(limit)
    
    result = await db.execute(query)
    workflows = result.scalars().all()
    return workflows


@router.get("/{workflow_id}", response_model=WorkflowResponse)
async def get_workflow(
    workflow_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get a specific workflow"""
    from sqlalchemy import select
    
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
    
    return workflow


@router.put("/{workflow_id}", response_model=WorkflowResponse)
async def update_workflow(
    workflow_id: int,
    workflow_data: WorkflowCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Update a workflow"""
    from sqlalchemy import select
    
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
    
    workflow.name = workflow_data.name
    workflow.description = workflow_data.description
    workflow.steps = workflow_data.steps
    workflow.variables = workflow_data.variables
    workflow.conditions = workflow_data.conditions
    
    await db.commit()
    await db.refresh(workflow)
    return workflow


@router.post("/{workflow_id}/execute")
async def execute_workflow(
    workflow_id: int,
    input_data: dict = {},
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Execute a workflow"""
    from sqlalchemy import select
    from agent_engine.workflow import WorkflowExecutor
    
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
    
    # Create execution record
    execution = WorkflowExecution(
        workflow_id=workflow_id,
        user_id=current_user["user_id"],
        input_data=input_data,
        status="running"
    )
    db.add(execution)
    await db.commit()
    await db.refresh(execution)
    
    try:
        # Execute workflow
        executor = WorkflowExecutor()
        result = await executor.execute(workflow, input_data)
        
        # Update execution record
        execution.status = "completed" if result.get("success") else "failed"
        execution.output_data = result
        execution.completed_at = datetime.utcnow()
        await db.commit()
        
        return {
            "execution_id": execution.id,
            "status": execution.status,
            "result": result
        }
    except Exception as e:
        execution.status = "failed"
        execution.output_data = {"error": str(e)}
        execution.completed_at = datetime.utcnow()
        await db.commit()
        
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Workflow execution failed: {str(e)}"
        )

