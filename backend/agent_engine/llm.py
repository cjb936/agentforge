"""
LLM client for multiple AI providers
"""

import httpx
import structlog
from typing import Dict, Any, Optional

from core.config import settings

logger = structlog.get_logger()


class LLMClient:
    """Client for interacting with LLM providers"""
    
    def __init__(self):
        self.openai_api_key = settings.OPENAI_API_KEY
        self.anthropic_api_key = settings.ANTHROPIC_API_KEY
        self.default_model = settings.DEFAULT_AI_MODEL
    
    async def generate(
        self,
        model: str,
        prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        system_prompt: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Generate text using LLM
        
        Args:
            model: Model identifier (e.g., gpt-4, claude-3)
            prompt: User prompt
            temperature: Sampling temperature
            max_tokens: Maximum tokens to generate
            system_prompt: Optional system prompt
        
        Returns:
            Response with text, tokens_used, and cost
        """
        # Determine provider from model
        if model.startswith("gpt") or model.startswith("o1"):
            return await self._generate_openai(model, prompt, temperature, max_tokens, system_prompt)
        elif model.startswith("claude"):
            return await self._generate_anthropic(model, prompt, temperature, max_tokens, system_prompt)
        else:
            # Default to OpenAI
            return await self._generate_openai(
                self.default_model, prompt, temperature, max_tokens, system_prompt
            )
    
    async def _generate_openai(
        self,
        model: str,
        prompt: str,
        temperature: float,
        max_tokens: int,
        system_prompt: Optional[str]
    ) -> Dict[str, Any]:
        """Generate using OpenAI API"""
        if not self.openai_api_key:
            raise ValueError("OpenAI API key not configured")
        
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {self.openai_api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": model,
                    "messages": messages,
                    "temperature": temperature,
                    "max_tokens": max_tokens
                },
                timeout=60.0
            )
            response.raise_for_status()
            data = response.json()
        
        text = data["choices"][0]["message"]["content"]
        tokens_used = data["usage"]["total_tokens"]
        
        # Estimate cost (rough calculation)
        cost = self._estimate_openai_cost(model, tokens_used)
        
        return {
            "text": text,
            "tokens_used": tokens_used,
            "cost": cost,
            "model": model
        }
    
    async def _generate_anthropic(
        self,
        model: str,
        prompt: str,
        temperature: float,
        max_tokens: int,
        system_prompt: Optional[str]
    ) -> Dict[str, Any]:
        """Generate using Anthropic API"""
        if not self.anthropic_api_key:
            raise ValueError("Anthropic API key not configured")
        
        messages = [{"role": "user", "content": prompt}]
        
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        
        if system_prompt:
            payload["system"] = system_prompt
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": self.anthropic_api_key,
                    "anthropic-version": "2023-06-01",
                    "Content-Type": "application/json"
                },
                json=payload,
                timeout=60.0
            )
            response.raise_for_status()
            data = response.json()
        
        text = data["content"][0]["text"]
        tokens_used = data["usage"]["input_tokens"] + data["usage"]["output_tokens"]
        
        # Estimate cost
        cost = self._estimate_anthropic_cost(model, tokens_used)
        
        return {
            "text": text,
            "tokens_used": tokens_used,
            "cost": cost,
            "model": model
        }
    
    def _estimate_openai_cost(self, model: str, tokens: int) -> float:
        """Estimate OpenAI API cost"""
        # Rough pricing estimates (per 1K tokens)
        pricing = {
            "gpt-4-turbo-preview": {"input": 0.01, "output": 0.03},
            "gpt-4": {"input": 0.03, "output": 0.06},
            "gpt-3.5-turbo": {"input": 0.0015, "output": 0.002},
        }
        
        model_pricing = pricing.get(model, pricing["gpt-3.5-turbo"])
        # Assume 50/50 input/output split
        cost = (tokens / 1000) * ((model_pricing["input"] + model_pricing["output"]) / 2)
        return round(cost, 4)
    
    def _estimate_anthropic_cost(self, model: str, tokens: int) -> float:
        """Estimate Anthropic API cost"""
        pricing = {
            "claude-3-opus": {"input": 0.015, "output": 0.075},
            "claude-3-sonnet": {"input": 0.003, "output": 0.015},
            "claude-3-haiku": {"input": 0.00025, "output": 0.00125},
        }
        
        model_pricing = pricing.get(model, pricing["claude-3-sonnet"])
        cost = (tokens / 1000) * ((model_pricing["input"] + model_pricing["output"]) / 2)
        return round(cost, 4)

