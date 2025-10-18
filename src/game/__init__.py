"""Game logic package for Robotron AI."""

from .geometry import get_distance, get_fire_direction, direction_compensate
from .entities import (
    is_civilian, is_enemy, is_chase_enemy, is_priority_enemy,
    is_projectile, is_hulk, is_obstacle, is_dangerous,
    is_player, is_bullet, should_avoid, should_shoot
)

__all__ = [
    # Geometry
    "get_distance",
    "get_fire_direction",
    "direction_compensate",
    # Entities
    "is_civilian",
    "is_enemy",
    "is_chase_enemy",
    "is_priority_enemy",
    "is_projectile",
    "is_hulk",
    "is_obstacle",
    "is_dangerous",
    "is_player",
    "is_bullet",
    "should_avoid",
    "should_shoot",
]
