"""
Workflow wrapper class for AgentForge SDK
"""

from typing import Dict, Any, List, Optional
from .client import AgentForgeClient


class Workflow:
    """Workflow wrapper class"""
    
    def __init__(self, client: AgentForgeClient, workflow_id: int, data: Optional[Dict[str, Any]] = None):
        self.client = client
        self.id = workflow_id
        self._data = data or {}
    
    @property
    def name(self) -> str:
        """Get workflow name"""
        return self._data.get("name", "")
    
    @property
    def description(self) -> str:
        """Get workflow description"""
        return self._data.get("description", "")
    
    @property
    def steps(self) -> List[Dict[str, Any]]:
        """Get workflow steps"""
        return self._data.get("steps", [])
    
    def refresh(self) -> "Workflow":
        """Refresh workflow data from API"""
        self._data = self.client.get_workflow(self.id)
        return self
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the workflow"""
        return self.client.execute_workflow(self.id, input_data)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return self._data
