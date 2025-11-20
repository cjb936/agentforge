"""
Backup and restore API routes
"""

from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import json
from datetime import datetime

from core.database import get_db
from models.agent import Agent
from models.workflow import Workflow
from models.integration import Integration
from api.routes.auth import get_current_user

router = APIRouter()


@router.get("/export")
async def export_backup(
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Export complete backup of user's data"""
    backup_data = {
        "version": "1.0",
        "exported_at": datetime.utcnow().isoformat(),
        "user_id": current_user["user_id"],
        "agents": [],
        "workflows": [],
        "integrations": []
    }
    
    # Export agents
    agents_result = await db.execute(
        select(Agent).where(Agent.user_id == current_user["user_id"])
    )
    for agent in agents_result.scalars().all():
        backup_data["agents"].append({
            "name": agent.name,
            "description": agent.description,
            "model": agent.model,
            "config": agent.config,
            "triggers": agent.triggers,
            "integrations": agent.integrations,
        })
    
    # Export workflows
    workflows_result = await db.execute(
        select(Workflow).where(Workflow.user_id == current_user["user_id"])
    )
    for workflow in workflows_result.scalars().all():
        backup_data["workflows"].append({
            "name": workflow.name,
            "description": workflow.description,
            "steps": workflow.steps,
            "variables": workflow.variables,
            "conditions": workflow.conditions,
        })
    
    # Export integrations (without sensitive data)
    integrations_result = await db.execute(
        select(Integration).where(Integration.user_id == current_user["user_id"])
    )
    for integration in integrations_result.scalars().all():
        backup_data["integrations"].append({
            "name": integration.name,
            "type": integration.type,
            # Exclude sensitive config
        })
    
    return Response(
        content=json.dumps(backup_data, indent=2),
        media_type="application/json",
        headers={
            "Content-Disposition": f'attachment; filename="agentforge_backup_{datetime.utcnow().strftime("%Y%m%d_%H%M%S")}.json"'
        }
    )


@router.post("/import")
async def import_backup(
    backup_data: dict,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Import backup data"""
    imported = {
        "agents": 0,
        "workflows": 0,
        "integrations": 0
    }
    
    # Import agents
    for agent_data in backup_data.get("agents", []):
        agent = Agent(
            name=f"{agent_data['name']} (Imported)",
            description=agent_data.get("description"),
            user_id=current_user["user_id"],
            model=agent_data.get("model", "gpt-4-turbo-preview"),
            config=agent_data.get("config", {}),
            triggers=agent_data.get("triggers", []),
            integrations=agent_data.get("integrations", []),
            status="draft",
            is_active=False
        )
        db.add(agent)
        imported["agents"] += 1
    
    # Import workflows
    for workflow_data in backup_data.get("workflows", []):
        workflow = Workflow(
            name=f"{workflow_data['name']} (Imported)",
            description=workflow_data.get("description"),
            user_id=current_user["user_id"],
            steps=workflow_data.get("steps", []),
            variables=workflow_data.get("variables", {}),
            conditions=workflow_data.get("conditions", []),
            status="draft",
            is_active=False
        )
        db.add(workflow)
        imported["workflows"] += 1
    
    await db.commit()
    
    return {
        "message": "Backup imported successfully",
        "imported": imported
    }

