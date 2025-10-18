"""Default AI strategy using the refactored decision engine."""

from typing import List, Tuple
from .base_strategy import BaseStrategy
from ..decision_engine import choose_outputs
from ...config.constants import Y_AXIS_INVERSION, CENTER_X, CENTER_Y


class DefaultStrategy(BaseStrategy):
    """
    Default AI strategy using the refactored choose_outputs function.

    This is the original AI from yolo_detect.py, now modularized.
    """

    def __init__(self):
        self.prior_player_x = CENTER_X
        self.prior_player_y = CENTER_Y

    def decide(self, sprite_data: List[Tuple]) -> Tuple[int, int]:
        """
        Make a decision using the default AI.

        Args:
            sprite_data: List of [x, y, type, confidence] detections

        Returns:
            Tuple of (move_direction, fire_direction)
        """
        # Call the main decision engine
        move, shoot, player_x, player_y, player_found = choose_outputs(
            sprite_data,
            self.prior_player_x,
            self.prior_player_y
        )

        # Update player position for next frame
        if player_found:
            self.prior_player_x = player_x
            self.prior_player_y = player_y

        return (move, shoot)

    def reset(self):
        """Reset to center position."""
        self.prior_player_x = CENTER_X
        self.prior_player_y = CENTER_Y
