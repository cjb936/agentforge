"""
AgentForge Python SDK Client
"""

import requests
from typing import Dict, Any, Optional, List
from .agent import Agent
from .workflow import Workflow


class AgentForgeClient:
    """Python SDK client for AgentForge"""
    
    def __init__(self, api_key: str, base_url: str = "https://api.agentforge.com"):
        self.api_key = api_key
        self.base_url = base_url
        self.headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    def _request(
        self,
        method: str,
        endpoint: str,
        json: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Internal method for making API requests"""
        url = f"{self.base_url}{endpoint}" if not endpoint.startswith('http') else endpoint
        response = requests.request(
            method=method,
            url=url,
            headers=self.headers,
            json=json,
            params=params
        )
        response.raise_for_status()
        return response.json()
    
    # Agent methods
    def create_agent(
        self,
        name: str,
        description: str = "",
        model: str = "gpt-4-turbo-preview",
        config: Optional[Dict[str, Any]] = None
    ) -> Agent:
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
        
        data = self._request('POST', '/api/v1/agents', json=payload)
        return Agent(self, data)
    
    def execute_agent(
        self,
        agent_id: int,
        input_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute an agent"""
        return self._request(
            'POST',
            f'/api/v1/agents/{agent_id}/execute',
            json={"input_data": input_data}
        )
    
    def list_agents(self) -> List[Agent]:
        """List all agents"""
        data = self._request('GET', '/api/v1/agents')
        return [Agent(self, agent_data) for agent_data in data]
    
    def get_agent(self, agent_id: int) -> Agent:
        """Get agent details"""
        data = self._request('GET', f'/api/v1/agents/{agent_id}')
        return Agent(self, data)
    
    def update_agent(
        self,
        agent_id: int,
        name: Optional[str] = None,
        description: Optional[str] = None,
        model: Optional[str] = None,
        config: Optional[Dict[str, Any]] = None
    ) -> Agent:
        """Update an agent"""
        payload = {}
        if name is not None:
            payload['name'] = name
        if description is not None:
            payload['description'] = description
        if model is not None:
            payload['model'] = model
        if config is not None:
            payload['config'] = config
        
        data = self._request('PUT', f'/api/v1/agents/{agent_id}', json=payload)
        return Agent(self, data)
    
    def delete_agent(self, agent_id: int) -> bool:
        """Delete an agent"""
        self._request('DELETE', f'/api/v1/agents/{agent_id}')
        return True
    
    # Workflow methods
    def create_workflow(
        self,
        name: str,
        steps: List[Dict[str, Any]],
        description: str = ""
    ) -> Workflow:
        """Create a workflow"""
        payload = {
            "name": name,
            "description": description,
            "steps": steps
        }
        
        data = self._request('POST', '/api/v1/workflows', json=payload)
        return Workflow(self, data)
    
    def execute_workflow(
        self,
        workflow_id: int,
        input_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute a workflow"""
        return self._request(
            'POST',
            f'/api/v1/workflows/{workflow_id}/execute',
            json={"input_data": input_data}
        )
    
    def list_workflows(self) -> List[Workflow]:
        """List all workflows"""
        data = self._request('GET', '/api/v1/workflows')
        return [Workflow(self, workflow_data) for workflow_data in data]
    
    def get_workflow(self, workflow_id: int) -> Workflow:
        """Get workflow details"""
        data = self._request('GET', f'/api/v1/workflows/{workflow_id}')
        return Workflow(self, data)
    
    def update_workflow(
        self,
        workflow_id: int,
        name: Optional[str] = None,
        description: Optional[str] = None,
        steps: Optional[List[Dict[str, Any]]] = None
    ) -> Workflow:
        """Update a workflow"""
        payload = {}
        if name is not None:
            payload['name'] = name
        if description is not None:
            payload['description'] = description
        if steps is not None:
            payload['steps'] = steps
        
        data = self._request('PUT', f'/api/v1/workflows/{workflow_id}', json=payload)
        return Workflow(self, data)
    
    def delete_workflow(self, workflow_id: int) -> bool:
        """Delete a workflow"""
        self._request('DELETE', f'/api/v1/workflows/{workflow_id}')
        return True

