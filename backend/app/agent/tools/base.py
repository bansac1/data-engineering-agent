"""Base class for agent tools."""

from abc import ABC, abstractmethod
from typing import Any, Dict


class BaseTool(ABC):
    """Base class for all agent tools."""
    
    @abstractmethod
    async def execute(self, context: Dict[str, Any], **kwargs) -> Dict[str, Any]:
        """Execute the tool with given context and arguments."""
        pass