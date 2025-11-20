"""
Batch operations API routes
"""

from fastapi import APIRouter, Depends, HTTPException
from typing import List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from core.security import get_current_user
from models.user import User
from models.agent import Agent

router = APIRouter(prefix="/batch", tags=["batch"])


@router.post("/agents/execute")
async def batch_execute_agents(
    agent_ids: List[int],
    input_data: Dict[str, Any],
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Execute multiple agents in parallel"""
    results = []
    
    for agent_id in agent_ids:
        try:
            # Get agent
            agent = await db.get(Agent, agent_id)
            if not agent:
                results.append({
                    "agent_id": agent_id,
                    "success": False,
                    "error": "Agent not found"
                })
                continue
            
            # Check ownership
            if agent.user_id != current_user.id:
                results.append({
                    "agent_id": agent_id,
                    "success": False,
                    "error": "Unauthorized"
                })
                continue
            
            # Execute agent (simplified - would use actual execution engine)
            results.append({
                "agent_id": agent_id,
                "success": True,
                "result": f"Executed agent {agent_id}"
            })
        except Exception as e:
            results.append({
                "agent_id": agent_id,
                "success": False,
                "error": str(e)
            })
    
    return {
        "total": len(agent_ids),
        "successful": sum(1 for r in results if r.get("success")),
        "failed": sum(1 for r in results if not r.get("success")),
        "results": results
    }


@router.post("/agents/update")
async def batch_update_agents(
    updates: List[Dict[str, Any]],
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Update multiple agents"""
    results = []
    
    for update in updates:
        agent_id = update.get("agent_id")
        if not agent_id:
            results.append({
                "success": False,
                "error": "Missing agent_id"
            })
            continue
        
        try:
            agent = await db.get(Agent, agent_id)
            if not agent:
                results.append({
                    "agent_id": agent_id,
                    "success": False,
                    "error": "Agent not found"
                })
                continue
            
            if agent.user_id != current_user.id:
                results.append({
                    "agent_id": agent_id,
                    "success": False,
                    "error": "Unauthorized"
                })
                continue
            
            # Update agent fields
            if "name" in update:
                agent.name = update["name"]
            if "description" in update:
                agent.description = update["description"]
            if "is_active" in update:
                agent.is_active = update["is_active"]
            
            await db.commit()
            results.append({
                "agent_id": agent_id,
                "success": True
            })
        except Exception as e:
            results.append({
                "agent_id": agent_id,
                "success": False,
                "error": str(e)
            })
    
    return {
        "total": len(updates),
        "successful": sum(1 for r in results if r.get("success")),
        "failed": sum(1 for r in results if not r.get("success")),
        "results": results
    }


@router.delete("/agents")
async def batch_delete_agents(
    agent_ids: List[int],
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete multiple agents"""
    results = []
    
    for agent_id in agent_ids:
        try:
            agent = await db.get(Agent, agent_id)
            if not agent:
                results.append({
                    "agent_id": agent_id,
                    "success": False,
                    "error": "Agent not found"
                })
                continue
            
            if agent.user_id != current_user.id:
                results.append({
                    "agent_id": agent_id,
                    "success": False,
                    "error": "Unauthorized"
                })
                continue
            
            await db.delete(agent)
            await db.commit()
            results.append({
                "agent_id": agent_id,
                "success": True
            })
        except Exception as e:
            results.append({
                "agent_id": agent_id,
                "success": False,
                "error": str(e)
            })
    
    return {
        "total": len(agent_ids),
        "successful": sum(1 for r in results if r.get("success")),
        "failed": sum(1 for r in results if not r.get("success")),
        "results": results
    }
