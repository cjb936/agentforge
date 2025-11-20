"""
Jira integration
"""

import httpx
from typing import Dict, Any
import structlog
import base64

from integrations.base import BaseIntegration

logger = structlog.get_logger()


class JiraIntegration(BaseIntegration):
    """Jira integration for issue tracking"""
    
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """Execute Jira action"""
        if action == "create_issue":
            return await self._create_issue(params)
        elif action == "get_issue":
            return await self._get_issue(params)
        elif action == "update_issue":
            return await self._update_issue(params)
        elif action == "search_issues":
            return await self._search_issues(params)
        else:
            raise ValueError(f"Unknown Jira action: {action}")
    
    def _get_auth_header(self, email: str, api_token: str) -> str:
        """Generate Jira auth header"""
        credentials = f"{email}:{api_token}"
        encoded = base64.b64encode(credentials.encode()).decode()
        return f"Basic {encoded}"
    
    async def _create_issue(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a Jira issue"""
        try:
            base_url = params.get("base_url")
            email = params.get("email")
            api_token = params.get("api_token")
            project_key = params.get("project_key")
            issue_type = params.get("issue_type", "Task")
            summary = params.get("summary", "")
            description = params.get("description", "")
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{base_url}/rest/api/3/issue",
                    headers={
                        "Authorization": self._get_auth_header(email, api_token),
                        "Content-Type": "application/json"
                    },
                    json={
                        "fields": {
                            "project": {"key": project_key},
                            "summary": summary,
                            "description": {
                                "type": "doc",
                                "version": 1,
                                "content": [{
                                    "type": "paragraph",
                                    "content": [{"type": "text", "text": description}]
                                }]
                            },
                            "issuetype": {"name": issue_type}
                        }
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "issue_key": result.get("key"),
                "issue_id": result.get("id"),
                "issue": result
            }
        except Exception as e:
            logger.error("jira_create_issue_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_issue(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get a Jira issue"""
        try:
            base_url = params.get("base_url")
            email = params.get("email")
            api_token = params.get("api_token")
            issue_key = params.get("issue_key")
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{base_url}/rest/api/3/issue/{issue_key}",
                    headers={
                        "Authorization": self._get_auth_header(email, api_token)
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "issue": result
            }
        except Exception as e:
            logger.error("jira_get_issue_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _update_issue(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Update a Jira issue"""
        try:
            base_url = params.get("base_url")
            email = params.get("email")
            api_token = params.get("api_token")
            issue_key = params.get("issue_key")
            fields = params.get("fields", {})
            
            async with httpx.AsyncClient() as client:
                response = await client.put(
                    f"{base_url}/rest/api/3/issue/{issue_key}",
                    headers={
                        "Authorization": self._get_auth_header(email, api_token),
                        "Content-Type": "application/json"
                    },
                    json={"fields": fields},
                    timeout=30.0
                )
                response.raise_for_status()
            
            return {
                "success": True,
                "message": "Issue updated"
            }
        except Exception as e:
            logger.error("jira_update_issue_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _search_issues(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Search Jira issues"""
        try:
            base_url = params.get("base_url")
            email = params.get("email")
            api_token = params.get("api_token")
            jql = params.get("jql", "ORDER BY created DESC")
            max_results = params.get("max_results", 50)
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"{base_url}/rest/api/3/search",
                    headers={
                        "Authorization": self._get_auth_header(email, api_token)
                    },
                    params={
                        "jql": jql,
                        "maxResults": min(max_results, 100)
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "issues": result.get("issues", []),
                "total": result.get("total", 0)
            }
        except Exception as e:
            logger.error("jira_search_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_available_actions(self) -> list:
        """Get available Jira actions"""
        return [
            {
                "id": "create_issue",
                "name": "Create Issue",
                "description": "Create a new Jira issue",
                "params": {
                    "base_url": "string (Jira instance URL)",
                    "email": "string (Jira email)",
                    "api_token": "string (Jira API token)",
                    "project_key": "string",
                    "issue_type": "string (Task, Bug, Story, etc.)",
                    "summary": "string",
                    "description": "string (optional)"
                }
            },
            {
                "id": "get_issue",
                "name": "Get Issue",
                "description": "Get a Jira issue by key",
                "params": {
                    "base_url": "string",
                    "email": "string",
                    "api_token": "string",
                    "issue_key": "string"
                }
            },
            {
                "id": "update_issue",
                "name": "Update Issue",
                "description": "Update a Jira issue",
                "params": {
                    "base_url": "string",
                    "email": "string",
                    "api_token": "string",
                    "issue_key": "string",
                    "fields": "object"
                }
            },
            {
                "id": "search_issues",
                "name": "Search Issues",
                "description": "Search Jira issues using JQL",
                "params": {
                    "base_url": "string",
                    "email": "string",
                    "api_token": "string",
                    "jql": "string (JQL query)",
                    "max_results": "number (optional)"
                }
            }
        ]

