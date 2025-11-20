"""
AgentForge Python SDK Client
"""

import requests
from typing import Dict, Any, Optional, List


class AgentForgeClient:
    """Python SDK client for AgentForge"""
    
    def __init__(self, api_key: str, base_url: str = "https://api.agentforge.com"):
        self.api_key = api_key
        self.base_url = base_url
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def create_agent(
        self,
        name: str,
        description: str = "",
        model: str = "gpt-4-turbo-preview",
        config: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Create a new agent"""
        payload = {
            "name": name,
            "description": description,
            "model": model,
            "config": config or {
                "instructions": "You are a helpful assistant",
                "temperature": 0.7
            }
        }
        
        response = requests.post(
            f"{self.base_url}/api/v1/agents",
            headers=self.headers,
            json=payload
        )
        response.raise_for_status()
        return response.json()
    
    def execute_agent(
        self,
        agent_id: int,
        input_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute an agent"""
        response = requests.post(
            f"{self.base_url}/api/v1/agents/{agent_id}/execute",
            headers=self.headers,
            json={"input_data": input_data}
        )
        response.raise_for_status()
        return response.json()
    
    def list_agents(self) -> List[Dict[str, Any]]:
        """List all agents"""
        response = requests.get(
            f"{self.base_url}/api/v1/agents",
            headers=self.headers
        )
        response.raise_for_status()
        return response.json()
    
    def get_agent(self, agent_id: int) -> Dict[str, Any]:
        """Get agent details"""
        response = requests.get(
            f"{self.base_url}/api/v1/agents/{agent_id}",
            headers=self.headers
        )
        response.raise_for_status()
        return response.json()
    
    def create_workflow(
        self,
        name: str,
        steps: List[Dict[str, Any]],
        description: str = ""
    ) -> Dict[str, Any]:
        """Create a workflow"""
        payload = {
            "name": name,
            "description": description,
            "steps": steps
        }
        
        response = requests.post(
            f"{self.base_url}/api/v1/workflows",
            headers=self.headers,
            json=payload
        )
        response.raise_for_status()
        return response.json()

