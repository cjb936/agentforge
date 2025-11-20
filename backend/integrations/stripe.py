"""
Stripe integration for payment processing
"""

import httpx
from typing import Dict, Any
import structlog

from integrations.base import BaseIntegration

logger = structlog.get_logger()


class StripeIntegration(BaseIntegration):
    """Stripe integration for payment processing"""
    
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """Execute Stripe action"""
        if action == "create_customer":
            return await self._create_customer(params)
        elif action == "create_payment_intent":
            return await self._create_payment_intent(params)
        elif action == "create_subscription":
            return await self._create_subscription(params)
        elif action == "list_customers":
            return await self._list_customers(params)
        elif action == "get_customer":
            return await self._get_customer(params)
        else:
            raise ValueError(f"Unknown Stripe action: {action}")
    
    async def _create_customer(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a Stripe customer"""
        try:
            api_key = params.get("api_key")
            email = params.get("email")
            name = params.get("name")
            metadata = params.get("metadata", {})
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.stripe.com/v1/customers",
                    auth=(api_key, ""),
                    data={
                        "email": email,
                        "name": name,
                        **{f"metadata[{k}]": v for k, v in metadata.items()}
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            logger.info("stripe_customer_created", customer_id=result.get("id"))
            
            return {
                "success": True,
                "customer_id": result.get("id"),
                "customer": result
            }
        except Exception as e:
            logger.error("stripe_create_customer_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _create_payment_intent(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a payment intent"""
        try:
            api_key = params.get("api_key")
            amount = params.get("amount")  # in cents
            currency = params.get("currency", "usd")
            customer_id = params.get("customer_id")
            metadata = params.get("metadata", {})
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.stripe.com/v1/payment_intents",
                    auth=(api_key, ""),
                    data={
                        "amount": amount,
                        "currency": currency,
                        "customer": customer_id,
                        **{f"metadata[{k}]": v for k, v in metadata.items()}
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "payment_intent_id": result.get("id"),
                "client_secret": result.get("client_secret"),
                "payment_intent": result
            }
        except Exception as e:
            logger.error("stripe_create_payment_intent_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _create_subscription(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a subscription"""
        try:
            api_key = params.get("api_key")
            customer_id = params.get("customer_id")
            price_id = params.get("price_id")
            metadata = params.get("metadata", {})
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.stripe.com/v1/subscriptions",
                    auth=(api_key, ""),
                    data={
                        "customer": customer_id,
                        "items": [{"price": price_id}],
                        **{f"metadata[{k}]": v for k, v in metadata.items()}
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "subscription_id": result.get("id"),
                "subscription": result
            }
        except Exception as e:
            logger.error("stripe_create_subscription_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _list_customers(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """List Stripe customers"""
        try:
            api_key = params.get("api_key")
            limit = params.get("limit", 10)
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    "https://api.stripe.com/v1/customers",
                    auth=(api_key, ""),
                    params={"limit": limit},
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "customers": result.get("data", []),
                "has_more": result.get("has_more", False)
            }
        except Exception as e:
            logger.error("stripe_list_customers_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_customer(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get a Stripe customer"""
        try:
            api_key = params.get("api_key")
            customer_id = params.get("customer_id")
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://api.stripe.com/v1/customers/{customer_id}",
                    auth=(api_key, ""),
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "customer": result
            }
        except Exception as e:
            logger.error("stripe_get_customer_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_available_actions(self) -> list:
        """Get available Stripe actions"""
        return [
            {
                "id": "create_customer",
                "name": "Create Customer",
                "description": "Create a new Stripe customer",
                "params": {
                    "api_key": "string (Stripe API key)",
                    "email": "string",
                    "name": "string (optional)",
                    "metadata": "object (optional)"
                }
            },
            {
                "id": "create_payment_intent",
                "name": "Create Payment Intent",
                "description": "Create a payment intent for processing payments",
                "params": {
                    "api_key": "string",
                    "amount": "number (in cents)",
                    "currency": "string (default: usd)",
                    "customer_id": "string (optional)",
                    "metadata": "object (optional)"
                }
            },
            {
                "id": "create_subscription",
                "name": "Create Subscription",
                "description": "Create a subscription for a customer",
                "params": {
                    "api_key": "string",
                    "customer_id": "string",
                    "price_id": "string",
                    "metadata": "object (optional)"
                }
            },
            {
                "id": "list_customers",
                "name": "List Customers",
                "description": "List Stripe customers",
                "params": {
                    "api_key": "string",
                    "limit": "number (optional, default: 10)"
                }
            },
            {
                "id": "get_customer",
                "name": "Get Customer",
                "description": "Get customer details by ID",
                "params": {
                    "api_key": "string",
                    "customer_id": "string"
                }
            }
        ]

