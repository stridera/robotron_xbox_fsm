"""Base class for AI strategies."""

from abc import ABC, abstractmethod
from typing import List, Tuple


class BaseStrategy(ABC):
    """Abstract base class for AI decision strategies."""

    @abstractmethod
    def decide(self, sprite_data: List[Tuple]) -> Tuple[int, int]:
        """
        Make a decision based on current game state.

        Args:
            sprite_data: List of detected objects [x, y, type, confidence]

        Returns:
            Tuple of (move_direction, fire_direction) where directions are 0-8
        """
        pass

    @abstractmethod
    def reset(self):
        """Reset strategy state (called when game restarts)."""
        pass
