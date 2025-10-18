"""
Expert FSM v6 Strategy - Goal-Oriented Planning with Entity Tracking

This module integrates the Expert FSM v6 as a strategy for the Robotron AI system.
The expert FSM implementation is in expert_fsm_v6_impl.py (copied from expert_fsm_v6.py).
"""

from typing import List, Tuple
from .base_strategy import BaseStrategy
from .expert_fsm_v6_impl import ExpertFSMv6, BOARD_WIDTH, BOARD_HEIGHT
from ...config.constants import Y_AXIS_INVERSION


class ExpertFSMv6Strategy(BaseStrategy):
    """
    Expert FSM v6 integrated as a strategy.

    Features:
    - Entity tracking with velocity calculation
    - Goal-oriented planning
    - Trajectory prediction for bullets
    - Perpendicular bullet dodging
    - Lead shots for moving enemies
    - Escape corridor planning
    """

    def __init__(self):
        self.fsm = ExpertFSMv6()

    def decide(self, sprite_data: List[Tuple]) -> Tuple[int, int]:
        """
        Make a decision using Expert FSM v6.

        Args:
            sprite_data: List of [x, y, type, confidence] detections
                        (Y-axis is already inverted in our system)

        Returns:
            Tuple of (move_direction, fire_direction)
        """
        # Expert FSM expects [x, y, type] tuples
        # Our sprite_data is [x, y, type, confidence] with inverted Y
        # Need to convert back to expert FSM's coordinate system

        expert_sprite_data = []
        for sprite in sprite_data:
            x, y, sprite_type, confidence = sprite

            # Invert Y back to expert FSM's coordinate system
            # Our system: Y increases upward (inverted from screen coords)
            # Expert FSM: Y increases downward (screen coords)
            expert_y = Y_AXIS_INVERSION - y

            expert_sprite_data.append((x, expert_y, sprite_type))

        # Call expert FSM
        move, fire = self.fsm.decide_action(expert_sprite_data)

        return (move, fire)

    def reset(self):
        """Reset expert FSM state."""
        self.fsm = ExpertFSMv6()
