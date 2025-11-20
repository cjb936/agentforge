"""
QuickBooks integration
"""

import httpx
from typing import Dict, Any
import structlog

from integrations.base import BaseIntegration

logger = structlog.get_logger()


class QuickBooksIntegration(BaseIntegration):
    """QuickBooks integration for accounting operations"""
    
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """Execute QuickBooks action"""
        if action == "create_invoice":
            return await self._create_invoice(params)
        elif action == "get_customer":
            return await self._get_customer(params)
        elif action == "create_customer":
            return await self._create_customer(params)
        elif action == "get_transactions":
            return await self._get_transactions(params)
        else:
            raise ValueError(f"Unknown QuickBooks action: {action}")
    
    async def _create_invoice(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a QuickBooks invoice"""
        try:
            access_token = params.get("access_token")
            realm_id = params.get("realm_id")
            customer_id = params.get("customer_id")
            line_items = params.get("line_items", [])
            due_date = params.get("due_date")
            
            invoice_data = {
                "Line": [
                    {
                        "Amount": item.get("amount"),
                        "DetailType": "SalesItemLineDetail",
                        "SalesItemLineDetail": {
                            "ItemRef": {
                                "value": item.get("item_id")
                            }
                        }
                    }
                    for item in line_items
                ],
                "CustomerRef": {
                    "value": customer_id
                }
            }
            
            if due_date:
                invoice_data["DueDate"] = due_date
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://sandbox-quickbooks.api.intuit.com/v3/company/{realm_id}/invoice",
                    headers={
                        "Authorization": f"Bearer {access_token}",
                        "Content-Type": "application/json",
                        "Accept": "application/json"
                    },
                    json=invoice_data,
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "invoice_id": result.get("Invoice", {}).get("Id"),
                "invoice": result.get("Invoice", {})
            }
        except Exception as e:
            logger.error("quickbooks_create_invoice_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_customer(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get a QuickBooks customer"""
        try:
            access_token = params.get("access_token")
            realm_id = params.get("realm_id")
            customer_id = params.get("customer_id")
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://sandbox-quickbooks.api.intuit.com/v3/company/{realm_id}/customers/{customer_id}",
                    headers={
                        "Authorization": f"Bearer {access_token}",
                        "Accept": "application/json"
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "customer": result.get("QueryResponse", {}).get("Customer", [{}])[0]
            }
        except Exception as e:
            logger.error("quickbooks_get_customer_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _create_customer(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a QuickBooks customer"""
        try:
            access_token = params.get("access_token")
            realm_id = params.get("realm_id")
            name = params.get("name", "")
            email = params.get("email", "")
            
            customer_data = {
                "DisplayName": name,
                "PrimaryEmailAddr": {
                    "Address": email
                }
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://sandbox-quickbooks.api.intuit.com/v3/company/{realm_id}/customer",
                    headers={
                        "Authorization": f"Bearer {access_token}",
                        "Content-Type": "application/json",
                        "Accept": "application/json"
                    },
                    json=customer_data,
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "customer_id": result.get("Customer", {}).get("Id"),
                "customer": result.get("Customer", {})
            }
        except Exception as e:
            logger.error("quickbooks_create_customer_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_transactions(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get QuickBooks transactions"""
        try:
            access_token = params.get("access_token")
            realm_id = params.get("realm_id")
            start_date = params.get("start_date")
            end_date = params.get("end_date")
            
            query = f"SELECT * FROM Transaction WHERE TxnDate >= '{start_date}' AND TxnDate <= '{end_date}'"
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://sandbox-quickbooks.api.intuit.com/v3/company/{realm_id}/query",
                    headers={
                        "Authorization": f"Bearer {access_token}",
                        "Accept": "application/json"
                    },
                    params={"query": query},
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "transactions": result.get("QueryResponse", {}).get("Transaction", []),
                "count": len(result.get("QueryResponse", {}).get("Transaction", []))
            }
        except Exception as e:
            logger.error("quickbooks_get_transactions_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_available_actions(self) -> list:
        """Get available QuickBooks actions"""
        return [
            {
                "id": "create_invoice",
                "name": "Create Invoice",
                "description": "Create a QuickBooks invoice",
                "params": {
                    "access_token": "string (OAuth token)",
                    "realm_id": "string (company ID)",
                    "customer_id": "string",
                    "line_items": "array",
                    "due_date": "string (optional)"
                }
            },
            {
                "id": "get_customer",
                "name": "Get Customer",
                "description": "Get a customer by ID",
                "params": {
                    "access_token": "string",
                    "realm_id": "string",
                    "customer_id": "string"
                }
            },
            {
                "id": "create_customer",
                "name": "Create Customer",
                "description": "Create a new customer",
                "params": {
                    "access_token": "string",
                    "realm_id": "string",
                    "name": "string",
                    "email": "string (optional)"
                }
            },
            {
                "id": "get_transactions",
                "name": "Get Transactions",
                "description": "Get transactions for a date range",
                "params": {
                    "access_token": "string",
                    "realm_id": "string",
                    "start_date": "string (YYYY-MM-DD)",
                    "end_date": "string (YYYY-MM-DD)"
                }
            }
        ]

