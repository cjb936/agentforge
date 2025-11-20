"""
AI Assistant API routes for chat-based agent creation
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import Optional
import time

from core.database import get_db
from models.agent import Agent
from agent_engine.llm import LLMClient
from api.routes.auth import get_current_user

router = APIRouter()


class ChatMessage(BaseModel):
    message: str
    conversation_id: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    conversation_id: str
    suggested_agent: Optional[dict] = None


@router.post("/chat", response_model=ChatResponse)
async def chat_with_assistant(
    chat_data: ChatMessage,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Chat with AI assistant to create agents"""
    llm = LLMClient()
    
    # Build context about user's existing agents
    existing_agents_result = await db.execute(
        select(Agent).where(Agent.user_id == current_user["user_id"]).limit(5)
    )
    existing_agents = existing_agents_result.scalars().all()
    
    context = f"""
    User wants to create an AI agent. They currently have {len(existing_agents)} agents.
    Help them understand what they need and suggest an agent configuration.
    
    User message: {chat_data.message}
    
    Respond with:
    1. A helpful response about creating the agent
    2. A suggested agent configuration if appropriate
    """
    
    # Get AI response
    response = await llm.generate(
        model="gpt-4-turbo-preview",
        messages=[
            {"role": "system", "content": "You are an AI assistant helping users create AI agents. Be helpful and suggest configurations."},
            {"role": "user", "content": context}
        ],
        temperature=0.7
    )
    
    # Try to extract agent configuration from response
    suggested_agent = None
    if "agent" in chat_data.message.lower() or "create" in chat_data.message.lower():
        suggested_agent = {
            "name": "Suggested Agent",
            "description": "AI-generated agent based on your request",
            "model": "gpt-4-turbo-preview",
            "instructions": response[:500]  # First 500 chars as instructions
        }
    
    return {
        "response": response,
        "conversation_id": chat_data.conversation_id or f"conv_{current_user['user_id']}_{int(time.time())}",
        "suggested_agent": suggested_agent
    }


@router.post("/chat/create-agent")
async def create_agent_from_chat(
    agent_config: dict,
    db: AsyncSession = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Create an agent from AI assistant suggestion"""
    agent = Agent(
        name=agent_config.get("name", "New Agent"),
        description=agent_config.get("description", ""),
        user_id=current_user["user_id"],
        model=agent_config.get("model", "gpt-4-turbo-preview"),
        config={
            "instructions": agent_config.get("instructions", ""),
            "temperature": agent_config.get("temperature", 0.7),
            "max_tokens": agent_config.get("max_tokens", 2000)
        },
        status="draft",
        is_active=False
    )
    
    db.add(agent)
    await db.commit()
    await db.refresh(agent)
    
    return {
        "message": "Agent created from AI assistant",
        "agent_id": agent.id,
        "agent": {
            "id": agent.id,
            "name": agent.name,
            "description": agent.description
        }
    }

