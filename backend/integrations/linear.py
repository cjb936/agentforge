"""
Linear integration
"""

import httpx
from typing import Dict, Any
import structlog

from integrations.base import BaseIntegration

logger = structlog.get_logger()


class LinearIntegration(BaseIntegration):
    """Linear integration for issue tracking"""
    
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """Execute Linear action"""
        if action == "create_issue":
            return await self._create_issue(params)
        elif action == "get_issue":
            return await self._get_issue(params)
        elif action == "update_issue":
            return await self._update_issue(params)
        elif action == "list_issues":
            return await self._list_issues(params)
        else:
            raise ValueError(f"Unknown Linear action: {action}")
    
    async def _create_issue(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a Linear issue"""
        try:
            api_key = params.get("api_key")
            team_id = params.get("team_id")
            title = params.get("title", "")
            description = params.get("description", "")
            priority = params.get("priority", 0)
            
            query = """
            mutation CreateIssue($input: IssueCreateInput!) {
                issueCreate(input: $input) {
                    success
                    issue {
                        id
                        title
                        identifier
                    }
                }
            }
            """
            
            variables = {
                "input": {
                    "teamId": team_id,
                    "title": title,
                    "description": description,
                    "priority": priority
                }
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.linear.app/graphql",
                    headers={
                        "Authorization": api_key,
                        "Content-Type": "application/json"
                    },
                    json={"query": query, "variables": variables},
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": result.get("data", {}).get("issueCreate", {}).get("success", False),
                "issue": result.get("data", {}).get("issueCreate", {}).get("issue", {})
            }
        except Exception as e:
            logger.error("linear_create_issue_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_issue(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get a Linear issue"""
        try:
            api_key = params.get("api_key")
            issue_id = params.get("issue_id")
            
            query = f"""
            {{
                issue(id: "{issue_id}") {{
                    id
                    identifier
                    title
                    description
                    state {{
                        name
                    }}
                    priority
                }}
            }}
            """
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.linear.app/graphql",
                    headers={
                        "Authorization": api_key,
                        "Content-Type": "application/json"
                    },
                    json={"query": query},
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "issue": result.get("data", {}).get("issue", {})
            }
        except Exception as e:
            logger.error("linear_get_issue_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _update_issue(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Update a Linear issue"""
        try:
            api_key = params.get("api_key")
            issue_id = params.get("issue_id")
            updates = params.get("updates", {})
            
            query = """
            mutation UpdateIssue($id: String!, $input: IssueUpdateInput!) {
                issueUpdate(id: $id, input: $input) {
                    success
                    issue {
                        id
                        title
                    }
                }
            }
            """
            
            variables = {
                "id": issue_id,
                "input": updates
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.linear.app/graphql",
                    headers={
                        "Authorization": api_key,
                        "Content-Type": "application/json"
                    },
                    json={"query": query, "variables": variables},
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": result.get("data", {}).get("issueUpdate", {}).get("success", False),
                "issue": result.get("data", {}).get("issueUpdate", {}).get("issue", {})
            }
        except Exception as e:
            logger.error("linear_update_issue_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _list_issues(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """List Linear issues"""
        try:
            api_key = params.get("api_key")
            team_id = params.get("team_id")
            limit = params.get("limit", 50)
            
            query = f"""
            {{
                issues(filter: {{ team: {{ id: {{ eq: "{team_id}" }} }} }}, first: {limit}) {{
                    nodes {{
                        id
                        identifier
                        title
                        state {{
                            name
                        }}
                    }}
                }}
            }}
            """
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.linear.app/graphql",
                    headers={
                        "Authorization": api_key,
                        "Content-Type": "application/json"
                    },
                    json={"query": query},
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "issues": result.get("data", {}).get("issues", {}).get("nodes", [])
            }
        except Exception as e:
            logger.error("linear_list_issues_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_available_actions(self) -> list:
        """Get available Linear actions"""
        return [
            {
                "id": "create_issue",
                "name": "Create Issue",
                "description": "Create a new Linear issue",
                "params": {
                    "api_key": "string (Linear API key)",
                    "team_id": "string",
                    "title": "string",
                    "description": "string (optional)",
                    "priority": "number (0-4, optional)"
                }
            },
            {
                "id": "get_issue",
                "name": "Get Issue",
                "description": "Get a Linear issue by ID",
                "params": {
                    "api_key": "string",
                    "issue_id": "string"
                }
            },
            {
                "id": "update_issue",
                "name": "Update Issue",
                "description": "Update a Linear issue",
                "params": {
                    "api_key": "string",
                    "issue_id": "string",
                    "updates": "object"
                }
            },
            {
                "id": "list_issues",
                "name": "List Issues",
                "description": "List issues for a team",
                "params": {
                    "api_key": "string",
                    "team_id": "string",
                    "limit": "number (optional)"
                }
            }
        ]

