"""
RAG (Retrieval Augmented Generation) API routes
"""

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import structlog

from api.routes.auth import get_current_user
from api.routes.vector_store import search_vector_store
from agent_engine.llm import LLMClient

router = APIRouter()
logger = structlog.get_logger()


class RAGQuery(BaseModel):
    query: str
    store_id: str
    top_k: int = 5
    include_context: bool = True


@router.post("/query")
async def rag_query(
    rag_data: RAGQuery,
    current_user: dict = Depends(get_current_user)
):
    """Query with RAG - retrieve relevant context and generate response"""
    # Search vector store for relevant documents
    search_result = await search_vector_store(
        store_id=rag_data.store_id,
        query=rag_data.query,
        top_k=rag_data.top_k,
        db=None,  # Would pass actual db
        current_user=current_user
    )
    
    # Build context from retrieved documents
    context = "\n\n".join([
        doc.get("content", "")
        for doc in search_result.get("results", [])
    ])
    
    # Generate response using LLM with context
    llm = LLMClient()
    
    prompt = f"""Based on the following context, answer the question.

Context:
{context}

Question: {rag_data.query}

Answer:"""
    
    response = await llm.generate(
        model="gpt-4-turbo-preview",
        messages=[
            {"role": "system", "content": "You are a helpful assistant that answers questions based on provided context."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.7
    )
    
    return {
        "query": rag_data.query,
        "response": response,
        "sources": [
            {
                "document_id": doc.get("document_id"),
                "similarity": doc.get("similarity"),
                "content": doc.get("content", "")[:200]  # Preview
            }
            for doc in search_result.get("results", [])
        ],
        "context_used": rag_data.include_context
    }


@router.post("/chat")
async def rag_chat(
    message: str,
    store_id: str,
    conversation_id: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    """Chat with RAG - conversational interface with context"""
    # Similar to rag_query but maintains conversation history
    # In production, would store conversation history
    
    result = await rag_query(
        rag_data=type('obj', (object,), {
            'query': message,
            'store_id': store_id,
            'top_k': 5,
            'include_context': True
        })(),
        current_user=current_user
    )
    
    return {
        "message": message,
        "response": result.get("response"),
        "conversation_id": conversation_id or f"conv_{current_user['user_id']}",
        "sources": result.get("sources", [])
    }

