"""
AgentForge Python SDK - Agent Class
"""

from typing import Dict, Any, Optional, List
from .client import AgentForgeClient


class Agent:
    """Agent class for managing AI agents"""
    
    def __init__(self, client: AgentForgeClient, agent_data: Dict[str, Any]):
        self.client = client
        self.id = agent_data.get('id')
        self.name = agent_data.get('name')
        self.description = agent_data.get('description', '')
        self.model = agent_data.get('model', 'gpt-4-turbo-preview')
        self.config = agent_data.get('config', {})
        self.status = agent_data.get('status', 'inactive')
        self.is_active = agent_data.get('is_active', False)
        self._data = agent_data
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute this agent"""
        return self.client.execute_agent(self.id, input_data)
    
    def update(
        self,
        name: Optional[str] = None,
        description: Optional[str] = None,
        model: Optional[str] = None,
        config: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Update agent properties"""
        payload = {}
        if name is not None:
            payload['name'] = name
        if description is not None:
            payload['description'] = description
        if model is not None:
            payload['model'] = model
        if config is not None:
            payload['config'] = config
        
        response = self.client._request(
            'PUT',
            f'/api/v1/agents/{self.id}',
            json=payload
        )
        self._update_from_data(response)
        return response
    
    def delete(self) -> bool:
        """Delete this agent"""
        self.client._request('DELETE', f'/api/v1/agents/{self.id}')
        return True
    
    def get_analytics(self) -> Dict[str, Any]:
        """Get analytics for this agent"""
        return self.client._request(
            'GET',
            f'/api/v1/agents/{self.id}/analytics'
        )
    
    def get_executions(
        self,
        limit: int = 10,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """Get execution history for this agent"""
        return self.client._request(
            'GET',
            f'/api/v1/agents/{self.id}/executions',
            params={'limit': limit, 'offset': offset}
        )
    
    def _update_from_data(self, data: Dict[str, Any]):
        """Update instance from API response"""
        self.name = data.get('name', self.name)
        self.description = data.get('description', self.description)
        self.model = data.get('model', self.model)
        self.config = data.get('config', self.config)
        self.status = data.get('status', self.status)
        self.is_active = data.get('is_active', self.is_active)
        self._data = data
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert agent to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'model': self.model,
            'config': self.config,
            'status': self.status,
            'is_active': self.is_active
        }
    
    def __repr__(self) -> str:
        return f"<Agent id={self.id} name='{self.name}' status='{self.status}'>"
