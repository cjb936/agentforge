"""
Base integration class
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional


class BaseIntegration(ABC):
    """Base class for all integrations"""
    
    @abstractmethod
    async def execute(self, action: str, params: Dict[str, Any]) -> Any:
        """
        Execute an integration action
        
        Args:
            action: Action to perform
            params: Action parameters
        
        Returns:
            Action result
        """
        pass
    
    @abstractmethod
    def get_available_actions(self) -> list:
        """Get list of available actions for this integration"""
        pass
    
    def validate_config(self, config: Dict[str, Any]) -> bool:
        """Validate integration configuration"""
        return True

