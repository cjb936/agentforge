"""
GitHub integration
"""

import httpx
from typing import Dict, Any
import structlog

from integrations.base import BaseIntegration

logger = structlog.get_logger()


class GitHubIntegration(BaseIntegration):
    """GitHub integration for repository management"""
    
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """Execute GitHub action"""
        if action == "create_issue":
            return await self._create_issue(params)
        elif action == "list_issues":
            return await self._list_issues(params)
        elif action == "create_pr":
            return await self._create_pr(params)
        elif action == "get_repo":
            return await self._get_repo(params)
        elif action == "create_webhook":
            return await self._create_webhook(params)
        else:
            raise ValueError(f"Unknown GitHub action: {action}")
    
    async def _create_issue(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a GitHub issue"""
        try:
            token = params.get("token")
            owner = params.get("owner")
            repo = params.get("repo")
            title = params.get("title")
            body = params.get("body", "")
            labels = params.get("labels", [])
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://api.github.com/repos/{owner}/{repo}/issues",
                    headers={
                        "Authorization": f"token {token}",
                        "Accept": "application/vnd.github.v3+json"
                    },
                    json={
                        "title": title,
                        "body": body,
                        "labels": labels
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            logger.info("github_issue_created", issue_number=result.get("number"))
            
            return {
                "success": True,
                "issue_number": result.get("number"),
                "issue": result
            }
        except Exception as e:
            logger.error("github_create_issue_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _list_issues(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """List GitHub issues"""
        try:
            token = params.get("token")
            owner = params.get("owner")
            repo = params.get("repo")
            state = params.get("state", "open")
            limit = params.get("limit", 30)
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://api.github.com/repos/{owner}/{repo}/issues",
                    headers={
                        "Authorization": f"token {token}",
                        "Accept": "application/vnd.github.v3+json"
                    },
                    params={
                        "state": state,
                        "per_page": min(limit, 100)
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "issues": result,
                "count": len(result)
            }
        except Exception as e:
            logger.error("github_list_issues_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _create_pr(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a pull request"""
        try:
            token = params.get("token")
            owner = params.get("owner")
            repo = params.get("repo")
            title = params.get("title")
            body = params.get("body", "")
            head = params.get("head")  # branch to merge from
            base = params.get("base", "main")  # branch to merge into
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://api.github.com/repos/{owner}/{repo}/pulls",
                    headers={
                        "Authorization": f"token {token}",
                        "Accept": "application/vnd.github.v3+json"
                    },
                    json={
                        "title": title,
                        "body": body,
                        "head": head,
                        "base": base
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "pr_number": result.get("number"),
                "pull_request": result
            }
        except Exception as e:
            logger.error("github_create_pr_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_repo(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get repository information"""
        try:
            token = params.get("token")
            owner = params.get("owner")
            repo = params.get("repo")
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://api.github.com/repos/{owner}/{repo}",
                    headers={
                        "Authorization": f"token {token}",
                        "Accept": "application/vnd.github.v3+json"
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "repository": result
            }
        except Exception as e:
            logger.error("github_get_repo_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _create_webhook(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Create a webhook for a repository"""
        try:
            token = params.get("token")
            owner = params.get("owner")
            repo = params.get("repo")
            webhook_url = params.get("webhook_url")
            events = params.get("events", ["push", "pull_request"])
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"https://api.github.com/repos/{owner}/{repo}/hooks",
                    headers={
                        "Authorization": f"token {token}",
                        "Accept": "application/vnd.github.v3+json"
                    },
                    json={
                        "name": "web",
                        "active": True,
                        "events": events,
                        "config": {
                            "url": webhook_url,
                            "content_type": "json"
                        }
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "webhook_id": result.get("id"),
                "webhook": result
            }
        except Exception as e:
            logger.error("github_create_webhook_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_available_actions(self) -> list:
        """Get available GitHub actions"""
        return [
            {
                "id": "create_issue",
                "name": "Create Issue",
                "description": "Create a new GitHub issue",
                "params": {
                    "token": "string (GitHub token)",
                    "owner": "string (repo owner)",
                    "repo": "string (repo name)",
                    "title": "string",
                    "body": "string (optional)",
                    "labels": "array (optional)"
                }
            },
            {
                "id": "list_issues",
                "name": "List Issues",
                "description": "List issues in a repository",
                "params": {
                    "token": "string",
                    "owner": "string",
                    "repo": "string",
                    "state": "string (open, closed, all)",
                    "limit": "number (optional)"
                }
            },
            {
                "id": "create_pr",
                "name": "Create Pull Request",
                "description": "Create a pull request",
                "params": {
                    "token": "string",
                    "owner": "string",
                    "repo": "string",
                    "title": "string",
                    "body": "string (optional)",
                    "head": "string (source branch)",
                    "base": "string (target branch, default: main)"
                }
            },
            {
                "id": "get_repo",
                "name": "Get Repository",
                "description": "Get repository information",
                "params": {
                    "token": "string",
                    "owner": "string",
                    "repo": "string"
                }
            },
            {
                "id": "create_webhook",
                "name": "Create Webhook",
                "description": "Create a webhook for a repository",
                "params": {
                    "token": "string",
                    "owner": "string",
                    "repo": "string",
                    "webhook_url": "string",
                    "events": "array (optional)"
                }
            }
        ]

