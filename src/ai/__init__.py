"""AI package for Robotron decision making."""

from .decision_engine import choose_outputs
from .pathfinding import get_move_direction, handle_wall_collisions, find_path_around_obstacles
from .threat_assessment import (
    assess_threat_level, calculate_object_velocity,
    update_motion_history, has_very_close_enemy,
    is_safe_to_rescue_civilian, find_safest_direction
)
from .strategy import (
    find_priority_spheroid_quark, is_good_shooting_position,
    find_best_civilian_to_rescue, find_best_civilian_to_pursue
)

__all__ = [
    "choose_outputs",
    "get_move_direction",
    "handle_wall_collisions",
    "find_path_around_obstacles",
    "assess_threat_level",
    "calculate_object_velocity",
    "update_motion_history",
    "has_very_close_enemy",
    "is_safe_to_rescue_civilian",
    "find_safest_direction",
    "find_priority_spheroid_quark",
    "is_good_shooting_position",
    "find_best_civilian_to_rescue",
    "find_best_civilian_to_pursue",
]
