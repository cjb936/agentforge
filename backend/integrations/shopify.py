"""
Shopify integration
"""

import httpx
from typing import Dict, Any
import structlog

from integrations.base import BaseIntegration

logger = structlog.get_logger()


class ShopifyIntegration(BaseIntegration):
    """Shopify integration for e-commerce operations"""
    
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """Execute Shopify action"""
        if action == "get_products":
            return await self._get_products(params)
        elif action == "create_product":
            return await self._create_product(params)
        elif action == "get_orders":
            return await self._get_orders(params)
        elif action == "get_customers":
            return await self._get_customers(params)
        elif action == "update_product":
            return await self._update_product(params)
        elif action == "create_order":
            return await self._create_order(params)
        elif action == "get_inventory":
            return await self._get_inventory(params)
        else:
            raise ValueError(f"Unknown Shopify action: {action}")
    
    async def _get_products(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get Shopify products"""
        try:
            shop_domain = params.get("shop_domain")
            access_token = params.get("access_token")
            limit = params.get("limit", 50)
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://{shop_domain}/admin/api/2024-01/products.json",
                    headers={
                        "X-Shopify-Access-Token": access_token
                    },
                    params={"limit": min(limit, 250)},
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "products": result.get("products", []),
                "count": len(result.get("products", []))
            }
        except Exception as e:
            logger.error("shopify_get_products_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _create_product(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a Shopify product"""
        try:
            shop_domain = params.get("shop_domain")
            access_token = params.get("access_token")
            product_data = params.get("product_data", {})
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://{shop_domain}/admin/api/2024-01/products.json",
                    headers={
                        "X-Shopify-Access-Token": access_token,
                        "Content-Type": "application/json"
                    },
                    json={"product": product_data},
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "product": result.get("product", {})
            }
        except Exception as e:
            logger.error("shopify_create_product_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_orders(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get Shopify orders"""
        try:
            shop_domain = params.get("shop_domain")
            access_token = params.get("access_token")
            limit = params.get("limit", 50)
            status = params.get("status", "any")
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://{shop_domain}/admin/api/2024-01/orders.json",
                    headers={
                        "X-Shopify-Access-Token": access_token
                    },
                    params={
                        "limit": min(limit, 250),
                        "status": status
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "orders": result.get("orders", []),
                "count": len(result.get("orders", []))
            }
        except Exception as e:
            logger.error("shopify_get_orders_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_customers(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get Shopify customers"""
        try:
            shop_domain = params.get("shop_domain")
            access_token = params.get("access_token")
            limit = params.get("limit", 50)
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://{shop_domain}/admin/api/2024-01/customers.json",
                    headers={
                        "X-Shopify-Access-Token": access_token
                    },
                    params={"limit": min(limit, 250)},
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "customers": result.get("customers", []),
                "count": len(result.get("customers", []))
            }
        except Exception as e:
            logger.error("shopify_get_customers_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _update_product(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Update a Shopify product"""
        try:
            shop_domain = params.get("shop_domain")
            access_token = params.get("access_token")
            product_id = params.get("product_id")
            product_data = params.get("product_data", {})
            
            async with httpx.AsyncClient() as client:
                response = await client.put(
                    f"https://{shop_domain}/admin/api/2024-01/products/{product_id}.json",
                    headers={
                        "X-Shopify-Access-Token": access_token,
                        "Content-Type": "application/json"
                    },
                    json={"product": product_data},
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "product": result.get("product", {})
            }
        except Exception as e:
            logger.error("shopify_update_product_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _create_order(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a Shopify order"""
        try:
            shop_domain = params.get("shop_domain")
            access_token = params.get("access_token")
            order_data = params.get("order_data", {})
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://{shop_domain}/admin/api/2024-01/orders.json",
                    headers={
                        "X-Shopify-Access-Token": access_token,
                        "Content-Type": "application/json"
                    },
                    json={"order": order_data},
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "order": result.get("order", {})
            }
        except Exception as e:
            logger.error("shopify_create_order_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_inventory(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get inventory levels"""
        try:
            shop_domain = params.get("shop_domain")
            access_token = params.get("access_token")
            location_id = params.get("location_id")
            
            async with httpx.AsyncClient() as client:
                url = f"https://{shop_domain}/admin/api/2024-01/inventory_levels.json"
                params_dict = {}
                if location_id:
                    params_dict["location_ids"] = location_id
                
                response = await client.get(
                    url,
                    headers={
                        "X-Shopify-Access-Token": access_token
                    },
                    params=params_dict,
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "inventory_levels": result.get("inventory_levels", []),
                "count": len(result.get("inventory_levels", []))
            }
        except Exception as e:
            logger.error("shopify_get_inventory_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_available_actions(self) -> list:
        """Get available Shopify actions"""
        return [
            {
                "id": "get_products",
                "name": "Get Products",
                "description": "Get list of Shopify products",
                "params": {
                    "shop_domain": "string (shop.myshopify.com)",
                    "access_token": "string (Shopify access token)",
                    "limit": "number (optional)"
                }
            },
            {
                "id": "create_product",
                "name": "Create Product",
                "description": "Create a new Shopify product",
                "params": {
                    "shop_domain": "string",
                    "access_token": "string",
                    "product_data": "object (product information)"
                }
            },
            {
                "id": "get_orders",
                "name": "Get Orders",
                "description": "Get Shopify orders",
                "params": {
                    "shop_domain": "string",
                    "access_token": "string",
                    "limit": "number (optional)",
                    "status": "string (any, open, closed, cancelled)"
                }
            },
            {
                "id": "get_customers",
                "name": "Get Customers",
                "description": "Get Shopify customers",
                "params": {
                    "shop_domain": "string",
                    "access_token": "string",
                    "limit": "number (optional)"
                }
            },
            {
                "id": "update_product",
                "name": "Update Product",
                "description": "Update a Shopify product",
                "params": {
                    "shop_domain": "string",
                    "access_token": "string",
                    "product_id": "string",
                    "product_data": "object (product information)"
                }
            },
            {
                "id": "create_order",
                "name": "Create Order",
                "description": "Create a new Shopify order",
                "params": {
                    "shop_domain": "string",
                    "access_token": "string",
                    "order_data": "object (order information)"
                }
            },
            {
                "id": "get_inventory",
                "name": "Get Inventory",
                "description": "Get inventory levels",
                "params": {
                    "shop_domain": "string",
                    "access_token": "string",
                    "location_id": "string (optional)"
                }
            }
        ]

