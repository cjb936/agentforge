"""
Agent wrapper class for AgentForge SDK
"""

from typing import Dict, Any, List, Optional
from .client import AgentForgeClient


class Agent:
    """Agent wrapper class"""
    
    def __init__(self, client: AgentForgeClient, agent_id: int, data: Optional[Dict[str, Any]] = None):
        self.client = client
        self.id = agent_id
        self._data = data or {}
    
    @property
    def name(self) -> str:
        """Get agent name"""
        return self._data.get("name", "")
    
    @property
    def description(self) -> str:
        """Get agent description"""
        return self._data.get("description", "")
    
    @property
    def is_active(self) -> bool:
        """Check if agent is active"""
        return self._data.get("is_active", False)
    
    def refresh(self) -> "Agent":
        """Refresh agent data from API"""
        self._data = self.client.get_agent(self.id)
        return self
    
    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the agent"""
        return self.client.execute_agent(self.id, input_data)
    
    def update(
        self,
        name: Optional[str] = None,
        description: Optional[str] = None,
        model: Optional[str] = None,
        config: Optional[Dict[str, Any]] = None
    ) -> "Agent":
        """Update the agent"""
        self.client.update_agent(
            self.id,
            name=name,
            description=description,
            model=model,
            config=config
        )
        return self.refresh()
    
    def delete(self) -> bool:
        """Delete the agent"""
        return self.client.delete_agent(self.id)
    
    def get_executions(self, limit: int = 10, offset: int = 0) -> List[Dict[str, Any]]:
        """Get agent execution history"""
        return self.client.get_agent_executions(self.id, limit=limit, offset=offset)
    
    def schedule(self, schedule_type: str, schedule_config: Dict[str, Any]) -> Dict[str, Any]:
        """Schedule the agent"""
        return self.client.schedule_agent(self.id, schedule_type, schedule_config)
    
    def unschedule(self) -> bool:
        """Unschedule the agent"""
        return self.client.unschedule_agent(self.id)
    
    def get_analytics(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get agent analytics"""
        return self.client.get_agent_analytics(self.id, start_date=start_date, end_date=end_date)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return self._data
