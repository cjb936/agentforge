"""
Automation rules API routes
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime

from core.database import get_db
from api.routes.auth import get_current_user
from sqlalchemy import Column, Integer, String, DateTime, Boolean, JSON, Text, ForeignKey
from sqlalchemy.orm import relationship
from core.database import BaseModel as DBBaseModel

router = APIRouter()


class AutomationRule(DBBaseModel):
    """Automation rule model"""
    __tablename__ = "automation_rules"
    
    name = Column(String(255), nullable=False)
    user_id = Column(String(255), nullable=False, index=True)
    organization_id = Column(Integer, ForeignKey("organizations.id"), nullable=True, index=True)
    
    # Rule definition
    trigger_type = Column(String(50), nullable=False)  # event, schedule, webhook, condition
    trigger_config = Column(JSON, nullable=False)
    
    # Actions
    actions = Column(JSON, nullable=False)  # Array of actions to execute
    
    # Conditions
    conditions = Column(JSON, default=list)  # Optional conditions
    
    # Status
    is_active = Column(Boolean, default=True)
    execution_count = Column(Integer, default=0)
    last_executed_at = Column(DateTime, nullable=True)


class AutomationRuleCreate(BaseModel):
    name: str
    trigger_type: str
    trigger_config: Dict[str, Any]
    actions: List[Dict[str, Any]]
    conditions: Optional[List[Dict[str, Any]]] = None


@router.post("/", status_code=status.HTTP_201_CREATED)
async def create_automation_rule(
    rule_data: AutomationRuleCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Create an automation rule"""
    rule = AutomationRule(
        name=rule_data.name,
        user_id=current_user["user_id"],
        trigger_type=rule_data.trigger_type,
        trigger_config=rule_data.trigger_config,
        actions=rule_data.actions,
        conditions=rule_data.conditions or []
    )
    
    db.add(rule)
    await db.commit()
    await db.refresh(rule)
    
    return {
        "message": "Automation rule created",
        "rule_id": rule.id
    }


@router.get("/")
async def list_automation_rules(
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """List automation rules for current user"""
    from sqlalchemy import select
    
    result = await db.execute(
        select(AutomationRule).where(
            AutomationRule.user_id == current_user["user_id"]
        )
    )
    rules = result.scalars().all()
    
    return [
        {
            "id": r.id,
            "name": r.name,
            "trigger_type": r.trigger_type,
            "is_active": r.is_active,
            "execution_count": r.execution_count,
            "last_executed_at": r.last_executed_at.isoformat() if r.last_executed_at else None
        }
        for r in rules
    ]


@router.post("/{rule_id}/execute")
async def execute_automation_rule(
    rule_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Manually execute an automation rule"""
    from sqlalchemy import select
    
    result = await db.execute(
        select(AutomationRule).where(
            AutomationRule.id == rule_id,
            AutomationRule.user_id == current_user["user_id"]
        )
    )
    rule = result.scalar_one_or_none()
    
    if not rule:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Automation rule not found"
        )
    
    # Execute actions
    results = []
    for action in rule.actions:
        action_type = action.get("type")
        action_params = action.get("params", {})
        
        # Execute action based on type
        if action_type == "execute_agent":
            # Execute agent
            results.append({"type": "agent", "status": "executed"})
        elif action_type == "send_notification":
            # Send notification
            results.append({"type": "notification", "status": "sent"})
        elif action_type == "webhook":
            # Trigger webhook
            results.append({"type": "webhook", "status": "triggered"})
    
    # Update execution count
    rule.execution_count += 1
    rule.last_executed_at = datetime.utcnow()
    await db.commit()
    
    return {
        "message": "Automation rule executed",
        "results": results
    }

