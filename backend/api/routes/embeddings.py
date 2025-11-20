"""
Embeddings API routes
"""

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from typing import List, Optional
import httpx
import structlog

from api.routes.auth import get_current_user
from core.config import settings

router = APIRouter()
logger = structlog.get_logger()


class EmbeddingRequest(BaseModel):
    text: str
    model: Optional[str] = "text-embedding-ada-002"


@router.post("/create")
async def create_embedding(
    request: EmbeddingRequest,
    current_user: dict = Depends(get_current_user)
):
    """Create embeddings for text"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.openai.com/v1/embeddings",
                headers={
                    "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "input": request.text,
                    "model": request.model
                },
                timeout=30.0
            )
            response.raise_for_status()
            result = response.json()
        
        return {
            "success": True,
            "embedding": result.get("data", [{}])[0].get("embedding", []),
            "model": result.get("model"),
            "usage": result.get("usage", {})
        }
    except Exception as e:
        logger.error("embedding_creation_failed", error=str(e))
        return {
            "success": False,
            "error": str(e)
        }


@router.post("/batch")
async def create_batch_embeddings(
    texts: List[str],
    model: Optional[str] = "text-embedding-ada-002",
    current_user: dict = Depends(get_current_user)
):
    """Create embeddings for multiple texts"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.openai.com/v1/embeddings",
                headers={
                    "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
                    "Content-Type": "application/json"
                },
                json={
                    "input": texts,
                    "model": model
                },
                timeout=60.0
            )
            response.raise_for_status()
            result = response.json()
        
        embeddings = [
            item.get("embedding", [])
            for item in result.get("data", [])
        ]
        
        return {
            "success": True,
            "embeddings": embeddings,
            "model": result.get("model"),
            "usage": result.get("usage", {})
        }
    except Exception as e:
        logger.error("batch_embedding_failed", error=str(e))
        return {
            "success": False,
            "error": str(e)
        }


@router.post("/similarity")
async def calculate_similarity(
    embedding1: List[float],
    embedding2: List[float],
    current_user: dict = Depends(get_current_user)
):
    """Calculate cosine similarity between two embeddings"""
    import numpy as np
    
    try:
        vec1 = np.array(embedding1)
        vec2 = np.array(embedding2)
        
        # Cosine similarity
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        similarity = dot_product / (norm1 * norm2) if (norm1 * norm2) > 0 else 0
        
        return {
            "success": True,
            "similarity": float(similarity)
        }
    except Exception as e:
        logger.error("similarity_calculation_failed", error=str(e))
        return {
            "success": False,
            "error": str(e)
        }

