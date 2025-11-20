"""
AI Model management API routes
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import List, Optional, Dict, Any

from core.database import get_db
from api.routes.auth import get_current_user

router = APIRouter()


class ModelConfig(BaseModel):
    name: str
    provider: str  # openai, anthropic, custom
    model_id: str
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    max_tokens: int = 4096
    temperature: float = 0.7
    cost_per_1k_tokens: Optional[float] = None


@router.post("/", status_code=status.HTTP_201_CREATED)
async def add_model(
    model_config: ModelConfig,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Add a custom AI model"""
    # In production, would store in Model table
    model = {
        "name": model_config.name,
        "provider": model_config.provider,
        "model_id": model_config.model_id,
        "api_key": model_config.api_key,  # Would be encrypted
        "base_url": model_config.base_url,
        "max_tokens": model_config.max_tokens,
        "temperature": model_config.temperature,
        "cost_per_1k_tokens": model_config.cost_per_1k_tokens,
        "user_id": current_user["user_id"],
        "is_active": True
    }
    
    return {
        "message": "Model added",
        "model_id": "model_123",
        "model": model
    }


@router.get("/")
async def list_models(
    provider: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """List available AI models"""
    # Default models
    default_models = [
        {
            "id": "gpt-4-turbo-preview",
            "name": "GPT-4 Turbo",
            "provider": "openai",
            "max_tokens": 128000,
            "cost_per_1k_tokens": 0.01
        },
        {
            "id": "gpt-3.5-turbo",
            "name": "GPT-3.5 Turbo",
            "provider": "openai",
            "max_tokens": 16385,
            "cost_per_1k_tokens": 0.001
        },
        {
            "id": "claude-3-opus",
            "name": "Claude 3 Opus",
            "provider": "anthropic",
            "max_tokens": 200000,
            "cost_per_1k_tokens": 0.015
        }
    ]
    
    # Filter by provider if specified
    if provider:
        default_models = [m for m in default_models if m["provider"] == provider]
    
    return {
        "models": default_models,
        "total": len(default_models)
    }


@router.get("/{model_id}/capabilities")
async def get_model_capabilities(
    model_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get model capabilities"""
    capabilities = {
        "supports_streaming": True,
        "supports_function_calling": True,
        "supports_vision": model_id.startswith("gpt-4") or "vision" in model_id,
        "max_context_length": 128000 if "gpt-4" in model_id else 16385,
        "supports_embeddings": False
    }
    
    return {
        "model_id": model_id,
        "capabilities": capabilities
    }

