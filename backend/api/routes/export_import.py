"""
Export and import functionality for agents and workflows
"""

from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
import json
from datetime import datetime

from core.database import get_db
from models.agent import Agent
from models.workflow import Workflow
from api.routes.auth import get_current_user
from sqlalchemy import select

router = APIRouter()


@router.get("/agents/{agent_id}/export")
async def export_agent(
    agent_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Export an agent as JSON"""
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
    
    export_data = {
        "version": "1.0",
        "type": "agent",
        "exported_at": datetime.utcnow().isoformat(),
        "agent": {
            "name": agent.name,
            "description": agent.description,
            "model": agent.model,
            "temperature": agent.temperature,
            "max_tokens": agent.max_tokens,
            "config": agent.config,
            "triggers": agent.triggers,
            "integrations": agent.integrations,
        }
    }
    
    return Response(
        content=json.dumps(export_data, indent=2),
        media_type="application/json",
        headers={
            "Content-Disposition": f'attachment; filename="agent_{agent.name}_{datetime.utcnow().strftime("%Y%m%d")}.json"'
        }
    )


@router.post("/agents/import")
async def import_agent(
    import_data: dict,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Import an agent from JSON"""
    if import_data.get("type") != "agent":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid import type"
        )
    
    agent_data = import_data.get("agent", {})
    
    agent = Agent(
        name=agent_data.get("name", "Imported Agent"),
        description=agent_data.get("description"),
        user_id=current_user["user_id"],
        model=agent_data.get("model", "gpt-4-turbo-preview"),
        temperature=agent_data.get("temperature", "0.7"),
        max_tokens=agent_data.get("max_tokens", 2000),
        config=agent_data.get("config", {}),
        triggers=agent_data.get("triggers", []),
        integrations=agent_data.get("integrations", []),
        status="draft",
        is_active=False
    )
    
    db.add(agent)
    await db.commit()
    await db.refresh(agent)
    
    return {
        "message": "Agent imported successfully",
        "agent_id": agent.id,
        "agent_name": agent.name
    }


@router.get("/workflows/{workflow_id}/export")
async def export_workflow(
    workflow_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Export a workflow as JSON"""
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
    
    export_data = {
        "version": "1.0",
        "type": "workflow",
        "exported_at": datetime.utcnow().isoformat(),
        "workflow": {
            "name": workflow.name,
            "description": workflow.description,
            "steps": workflow.steps,
            "variables": workflow.variables,
            "conditions": workflow.conditions,
        }
    }
    
    return Response(
        content=json.dumps(export_data, indent=2),
        media_type="application/json",
        headers={
            "Content-Disposition": f'attachment; filename="workflow_{workflow.name}_{datetime.utcnow().strftime("%Y%m%d")}.json"'
        }
    )


@router.post("/workflows/import")
async def import_workflow(
    import_data: dict,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Import a workflow from JSON"""
    if import_data.get("type") != "workflow":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid import type"
        )
    
    workflow_data = import_data.get("workflow", {})
    
    workflow = Workflow(
        name=workflow_data.get("name", "Imported Workflow"),
        description=workflow_data.get("description"),
        user_id=current_user["user_id"],
        steps=workflow_data.get("steps", []),
        variables=workflow_data.get("variables", {}),
        conditions=workflow_data.get("conditions", []),
        status="draft",
        is_active=False
    )
    
    db.add(workflow)
    await db.commit()
    await db.refresh(workflow)
    
    return {
        "message": "Workflow imported successfully",
        "workflow_id": workflow.id,
        "workflow_name": workflow.name
    }


@router.post("/bulk-export")
async def bulk_export(
    resource_ids: dict,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Export multiple agents and/or workflows"""
    export_data = {
        "version": "1.0",
        "type": "bulk",
        "exported_at": datetime.utcnow().isoformat(),
        "agents": [],
        "workflows": []
    }
    
    # Export agents
    if resource_ids.get("agent_ids"):
        result = await db.execute(
            select(Agent).where(
                Agent.id.in_(resource_ids["agent_ids"]),
                Agent.user_id == current_user["user_id"]
            )
        )
        agents = result.scalars().all()
        
        for agent in agents:
            export_data["agents"].append({
                "name": agent.name,
                "description": agent.description,
                "model": agent.model,
                "config": agent.config,
                "triggers": agent.triggers,
                "integrations": agent.integrations,
            })
    
    # Export workflows
    if resource_ids.get("workflow_ids"):
        result = await db.execute(
            select(Workflow).where(
                Workflow.id.in_(resource_ids["workflow_ids"]),
                Workflow.user_id == current_user["user_id"]
            )
        )
        workflows = result.scalars().all()
        
        for workflow in workflows:
            export_data["workflows"].append({
                "name": workflow.name,
                "description": workflow.description,
                "steps": workflow.steps,
                "variables": workflow.variables,
                "conditions": workflow.conditions,
            })
    
    return Response(
        content=json.dumps(export_data, indent=2),
        media_type="application/json",
        headers={
            "Content-Disposition": f'attachment; filename="agentforge_export_{datetime.utcnow().strftime("%Y%m%d")}.json"'
        }
    )

