"""
Streaming API routes for real-time agent responses
"""

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional, AsyncGenerator
import json
import structlog

from api.routes.auth import get_current_user
from agent_engine.llm import LLMProvider

router = APIRouter()
logger = structlog.get_logger()


class StreamingRequest(BaseModel):
    agent_id: int
    input_data: dict
    stream: bool = True


async def stream_agent_response(
    agent_id: int,
    input_data: dict,
    model: str = "gpt-4-turbo-preview"
) -> AsyncGenerator[str, None]:
    """Stream agent response"""
    llm = LLMProvider()
    
    # Build prompt from agent config
    prompt = input_data.get("prompt", "")
    
    try:
        # Stream from LLM
        async for chunk in llm.stream(
            model=model,
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": prompt}
            ]
        ):
            if chunk:
                yield f"data: {json.dumps({'chunk': chunk, 'type': 'content'})}\n\n"
        
        yield f"data: {json.dumps({'type': 'done'})}\n\n"
    except Exception as e:
        logger.error("streaming_error", error=str(e))
        yield f"data: {json.dumps({'type': 'error', 'error': str(e)})}\n\n"


@router.post("/agents/{agent_id}/stream")
async def stream_agent_execution(
    agent_id: int,
    input_data: dict,
    current_user: dict = Depends(get_current_user)
):
    """Stream agent execution in real-time"""
    return StreamingResponse(
        stream_agent_response(agent_id, input_data),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )


@router.post("/chat/stream")
async def stream_chat(
    message: str,
    conversation_id: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    """Stream chat responses"""
    async def generate():
        llm = LLMProvider()
        async for chunk in llm.stream(
            model="gpt-4-turbo-preview",
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": message}
            ]
        ):
            if chunk:
                yield f"data: {json.dumps({'chunk': chunk})}\n\n"
        yield f"data: {json.dumps({'done': True})}\n\n"
    
    return StreamingResponse(
        generate(),
        media_type="text/event-stream"
    )

