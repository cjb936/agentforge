"""
AgentForge Python SDK - Workflow Class
"""

from typing import Dict, Any, Optional, List
from .client import AgentForgeClient


class Workflow:
    """Workflow class for managing multi-step workflows"""
    
    def __init__(self, client: AgentForgeClient, workflow_data: Dict[str, Any]):
        self.client = client
        self.id = workflow_data.get('id')
        self.name = workflow_data.get('name')
        self.description = workflow_data.get('description', '')
        self.steps = workflow_data.get('steps', [])
        self.status = workflow_data.get('status', 'inactive')
        self.is_active = workflow_data.get('is_active', False)
        self._data = workflow_data
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute this workflow"""
        return self.client.execute_workflow(self.id, input_data)
    
    def update(
        self,
        name: Optional[str] = None,
        description: Optional[str] = None,
        steps: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """Update workflow properties"""
        payload = {}
        if name is not None:
            payload['name'] = name
        if description is not None:
            payload['description'] = description
        if steps is not None:
            payload['steps'] = steps
        
        response = self.client._request(
            'PUT',
            f'/api/v1/workflows/{self.id}',
            json=payload
        )
        self._update_from_data(response)
        return response
    
    def delete(self) -> bool:
        """Delete this workflow"""
        self.client._request('DELETE', f'/api/v1/workflows/{self.id}')
        return True
    
    def get_analytics(self) -> Dict[str, Any]:
        """Get analytics for this workflow"""
        return self.client._request(
            'GET',
            f'/api/v1/workflows/{self.id}/analytics'
        )
    
    def get_executions(
        self,
        limit: int = 10,
        offset: int = 0
    ) -> List[Dict[str, Any]]:
        """Get execution history for this workflow"""
        return self.client._request(
            'GET',
            f'/api/v1/workflows/{self.id}/executions',
            params={'limit': limit, 'offset': offset}
        )
    
    def add_step(self, step: Dict[str, Any]) -> Dict[str, Any]:
        """Add a step to the workflow"""
        self.steps.append(step)
        return self.update(steps=self.steps)
    
    def remove_step(self, step_index: int) -> Dict[str, Any]:
        """Remove a step from the workflow"""
        if 0 <= step_index < len(self.steps):
            self.steps.pop(step_index)
            return self.update(steps=self.steps)
        raise ValueError(f"Invalid step index: {step_index}")
    
    def _update_from_data(self, data: Dict[str, Any]):
        """Update instance from API response"""
        self.name = data.get('name', self.name)
        self.description = data.get('description', self.description)
        self.steps = data.get('steps', self.steps)
        self.status = data.get('status', self.status)
        self.is_active = data.get('is_active', self.is_active)
        self._data = data
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert workflow to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'steps': self.steps,
            'status': self.status,
            'is_active': self.is_active
        }
    
    def __repr__(self) -> str:
        return f"<Workflow id={self.id} name='{self.name}' steps={len(self.steps)}>"
