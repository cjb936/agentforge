"""
Integration management API routes - Enhanced
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime

from core.database import get_db
from models.integration import Integration
from integrations.registry import IntegrationRegistry
from api.routes.auth import get_current_user
from sqlalchemy import select

router = APIRouter()
integration_registry = IntegrationRegistry()


class IntegrationCreate(BaseModel):
    name: str
    type: str  # email, crm, database, api, etc.
    config: dict


class IntegrationResponse(BaseModel):
    id: int
    name: str
    type: str
    is_active: bool
    last_synced_at: Optional[datetime]
    usage_count: int
    created_at: datetime
    
    class Config:
        from_attributes = True


@router.post("/", response_model=IntegrationResponse, status_code=status.HTTP_201_CREATED)
async def create_integration(
    integration_data: IntegrationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Create a new integration"""
    # Verify integration type exists
    integration_class = integration_registry.get(integration_data.type)
    if not integration_class:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unknown integration type: {integration_data.type}"
        )
    
    # Validate config
    if not integration_class.validate_config(integration_data.config):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid integration configuration"
        )
    
    integration = Integration(
        name=integration_data.name,
        type=integration_data.type,
        user_id=current_user["user_id"],
        config=integration_data.config,
    )
    db.add(integration)
    await db.commit()
    await db.refresh(integration)
    return integration


@router.get("/", response_model=List[IntegrationResponse])
async def list_integrations(
    type_filter: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """List all integrations for the current user"""
    query = select(Integration).where(Integration.user_id == current_user["user_id"])
    
    if type_filter:
        query = query.where(Integration.type == type_filter)
    
    result = await db.execute(query)
    integrations = result.scalars().all()
    return integrations


@router.get("/types")
async def get_integration_types():
    """Get available integration types with details"""
    types = []
    
    for integration_type, integration in integration_registry.list().items():
        actions = integration.get_available_actions()
        types.append({
            "id": integration_type,
            "name": integration_type.replace("_", " ").title(),
            "description": f"{len(actions)} available actions",
            "actions_count": len(actions),
            "icon": _get_icon_for_type(integration_type)
        })
    
    return {
        "types": sorted(types, key=lambda x: x["name"]),
        "total": len(types)
    }


@router.get("/types/{integration_type}/actions")
async def get_integration_actions(integration_type: str):
    """Get available actions for an integration type"""
    integration = integration_registry.get(integration_type)
    
    if not integration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Integration type '{integration_type}' not found"
        )
    
    return {
        "integration_type": integration_type,
        "actions": integration.get_available_actions()
    }


@router.post("/{integration_id}/test")
async def test_integration(
    integration_id: int,
    action: str,
    params: dict,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Test an integration with a specific action"""
    result = await db.execute(
        select(Integration).where(
            Integration.id == integration_id,
            Integration.user_id == current_user["user_id"]
        )
    )
    integration = result.scalar_one_or_none()
    
    if not integration:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Integration not found"
        )
    
    # Get integration class
    integration_class = integration_registry.get(integration.type)
    if not integration_class:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Integration type not available"
        )
    
    # Merge stored config with test params
    test_params = {**integration.config, **params}
    
    # Execute action
    try:
        result = await integration_class.execute(action, test_params)
        return {
            "success": True,
            "result": result
        }
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


def _get_icon_for_type(integration_type: str) -> str:
    """Get icon for integration type"""
    icons = {
        "email": "📧",
        "slack": "💬",
        "github": "🐙",
        "stripe": "💳",
        "notion": "📝",
        "discord": "🎮",
        "twitter": "🐦",
        "shopify": "🛍️",
        "jira": "🎯",
        "trello": "📋",
        "asana": "✅",
    }
    return icons.get(integration_type, "🔌")
