"""
Twitter/X integration
"""

import httpx
from typing import Dict, Any
import structlog

from integrations.base import BaseIntegration

logger = structlog.get_logger()


class TwitterIntegration(BaseIntegration):
    """Twitter/X integration for social media automation"""
    
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """Execute Twitter action"""
        if action == "post_tweet":
            return await self._post_tweet(params)
        elif action == "get_tweet":
            return await self._get_tweet(params)
        elif action == "search_tweets":
            return await self._search_tweets(params)
        elif action == "get_user_timeline":
            return await self._get_user_timeline(params)
        else:
            raise ValueError(f"Unknown Twitter action: {action}")
    
    async def _post_tweet(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Post a tweet"""
        try:
            bearer_token = params.get("bearer_token")
            text = params.get("text", "")
            reply_to = params.get("reply_to")
            
            payload = {"text": text}
            if reply_to:
                payload["reply"] = {"in_reply_to_tweet_id": reply_to}
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://api.twitter.com/2/tweets",
                    headers={
                        "Authorization": f"Bearer {bearer_token}",
                        "Content-Type": "application/json"
                    },
                    json=payload,
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            logger.info("twitter_tweet_posted", tweet_id=result.get("data", {}).get("id"))
            
            return {
                "success": True,
                "tweet_id": result.get("data", {}).get("id"),
                "tweet": result
            }
        except Exception as e:
            logger.error("twitter_post_tweet_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_tweet(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get a tweet by ID"""
        try:
            bearer_token = params.get("bearer_token")
            tweet_id = params.get("tweet_id")
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://api.twitter.com/2/tweets/{tweet_id}",
                    headers={
                        "Authorization": f"Bearer {bearer_token}"
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "tweet": result
            }
        except Exception as e:
            logger.error("twitter_get_tweet_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _search_tweets(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Search for tweets"""
        try:
            bearer_token = params.get("bearer_token")
            query = params.get("query", "")
            max_results = params.get("max_results", 10)
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    "https://api.twitter.com/2/tweets/search/recent",
                    headers={
                        "Authorization": f"Bearer {bearer_token}"
                    },
                    params={
                        "query": query,
                        "max_results": min(max_results, 100)
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "tweets": result.get("data", []),
                "meta": result.get("meta", {})
            }
        except Exception as e:
            logger.error("twitter_search_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    async def _get_user_timeline(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Get user timeline"""
        try:
            bearer_token = params.get("bearer_token")
            user_id = params.get("user_id")
            max_results = params.get("max_results", 10)
            
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    f"https://api.twitter.com/2/users/{user_id}/tweets",
                    headers={
                        "Authorization": f"Bearer {bearer_token}"
                    },
                    params={
                        "max_results": min(max_results, 100)
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                result = response.json()
            
            return {
                "success": True,
                "tweets": result.get("data", []),
                "meta": result.get("meta", {})
            }
        except Exception as e:
            logger.error("twitter_get_timeline_failed", error=str(e))
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_available_actions(self) -> list:
        """Get available Twitter actions"""
        return [
            {
                "id": "post_tweet",
                "name": "Post Tweet",
                "description": "Post a new tweet",
                "params": {
                    "bearer_token": "string (Twitter Bearer Token)",
                    "text": "string (tweet content, max 280 chars)",
                    "reply_to": "string (optional, tweet ID to reply to)"
                }
            },
            {
                "id": "get_tweet",
                "name": "Get Tweet",
                "description": "Get a tweet by ID",
                "params": {
                    "bearer_token": "string",
                    "tweet_id": "string"
                }
            },
            {
                "id": "search_tweets",
                "name": "Search Tweets",
                "description": "Search for tweets",
                "params": {
                    "bearer_token": "string",
                    "query": "string (search query)",
                    "max_results": "number (optional, default: 10)"
                }
            },
            {
                "id": "get_user_timeline",
                "name": "Get User Timeline",
                "description": "Get tweets from a user's timeline",
                "params": {
                    "bearer_token": "string",
                    "user_id": "string",
                    "max_results": "number (optional)"
                }
            }
        ]

