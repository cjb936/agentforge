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
    
    def update_agent(
        self,
        agent_id: int,
        name: Optional[str] = None,
        description: Optional[str] = None,
        model: Optional[str] = None,
        config: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Update an agent"""
        payload = {}
        if name is not None:
            payload["name"] = name
        if description is not None:
            payload["description"] = description
        if model is not None:
            payload["model"] = model
        if config is not None:
            payload["config"] = config
        
        response = requests.put(
            f"{self.base_url}/api/v1/agents/{agent_id}",
            headers=self.headers,
            json=payload
        )
        response.raise_for_status()
        return response.json()
    
    def delete_agent(self, agent_id: int) -> bool:
        """Delete an agent"""
        response = requests.delete(
            f"{self.base_url}/api/v1/agents/{agent_id}",
            headers=self.headers
        )
        response.raise_for_status()
        return True
    
    def get_agent_executions(
        self,
        agent_id: int,
        limit: int = 10,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """Get agent execution history"""
        response = requests.get(
            f"{self.base_url}/api/v1/agents/{agent_id}/executions",
            headers=self.headers,
            params={"limit": limit, "offset": offset}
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
    
    def list_workflows(self) -> List[Dict[str, Any]]:
        """List all workflows"""
        response = requests.get(
            f"{self.base_url}/api/v1/workflows",
            headers=self.headers
        )
        response.raise_for_status()
        return response.json()
    
    def get_workflow(self, workflow_id: int) -> Dict[str, Any]:
        """Get workflow details"""
        response = requests.get(
            f"{self.base_url}/api/v1/workflows/{workflow_id}",
            headers=self.headers
        )
        response.raise_for_status()
        return response.json()
    
    def execute_workflow(
        self,
        workflow_id: int,
        input_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute a workflow"""
        response = requests.post(
            f"{self.base_url}/api/v1/workflows/{workflow_id}/execute",
            headers=self.headers,
            json={"input_data": input_data}
        )
        response.raise_for_status()
        return response.json()
    
    def list_templates(self, category: Optional[str] = None) -> List[Dict[str, Any]]:
        """List available templates"""
        params = {}
        if category:
            params["category"] = category
        
        response = requests.get(
            f"{self.base_url}/api/v1/templates",
            headers=self.headers,
            params=params
        )
        response.raise_for_status()
        return response.json()
    
    def create_agent_from_template(
        self,
        template_id: int,
        agent_name: str
    ) -> Dict[str, Any]:
        """Create an agent from a template"""
        response = requests.post(
            f"{self.base_url}/api/v1/templates/{template_id}/create-agent",
            headers=self.headers,
            params={"agent_name": agent_name}
        )
        response.raise_for_status()
        return response.json()
    
    def get_analytics_overview(self) -> Dict[str, Any]:
        """Get analytics overview"""
        response = requests.get(
            f"{self.base_url}/api/v1/analytics/overview",
            headers=self.headers
        )
        response.raise_for_status()
        return response.json()
    
    def get_agent_analytics(
        self,
        agent_id: int,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get agent-specific analytics"""
        params = {}
        if start_date:
            params["start_date"] = start_date
        if end_date:
            params["end_date"] = end_date
        
        response = requests.get(
            f"{self.base_url}/api/v1/analytics/agents/{agent_id}",
            headers=self.headers,
            params=params
        )
        response.raise_for_status()
        return response.json()
    
    def list_integrations(self) -> List[Dict[str, Any]]:
        """List available integrations"""
        response = requests.get(
            f"{self.base_url}/api/v1/integrations",
            headers=self.headers
        )
        response.raise_for_status()
        return response.json()
    
    def create_integration(
        self,
        integration_type: str,
        name: str,
        config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Create a new integration"""
        payload = {
            "integration_type": integration_type,
            "name": name,
            "config": config
        }
        
        response = requests.post(
            f"{self.base_url}/api/v1/integrations",
            headers=self.headers,
            json=payload
        )
        response.raise_for_status()
        return response.json()
    
    def schedule_agent(
        self,
        agent_id: int,
        schedule_type: str,
        schedule_config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Schedule an agent for automatic execution"""
        payload = {
            "schedule_type": schedule_type,
            "schedule_config": schedule_config
        }
        
        response = requests.post(
            f"{self.base_url}/api/v1/scheduler/agents/{agent_id}/schedule",
            headers=self.headers,
            json=payload
        )
        response.raise_for_status()
        return response.json()
    
    def unschedule_agent(self, agent_id: int) -> bool:
        """Remove agent schedule"""
        response = requests.delete(
            f"{self.base_url}/api/v1/scheduler/agents/{agent_id}/schedule",
            headers=self.headers
        )
        response.raise_for_status()
        return True

