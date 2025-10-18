"""
Game entity definitions and utility functions.

This module contains functions for categorizing and identifying game objects.
"""

from typing import List, Optional
from ..config.constants import (
    FAMILY, ENEMIES, CHASE_ENEMIES, PRIORITY_ENEMIES, PROJECTILES,
    HULK, OBSTACLE, PLAYER, BULLET
)


def is_civilian(obj_type: str) -> bool:
    """Check if object is a civilian."""
    return obj_type in FAMILY


def is_enemy(obj_type: str) -> bool:
    """Check if object is an enemy."""
    return obj_type in ENEMIES


def is_chase_enemy(obj_type: str) -> bool:
    """Check if object is a chase enemy (Spheroid/Quark)."""
    return obj_type in CHASE_ENEMIES


def is_priority_enemy(obj_type: str) -> bool:
    """Check if object is a priority enemy."""
    return obj_type in PRIORITY_ENEMIES


def is_projectile(obj_type: str) -> bool:
    """Check if object is a projectile."""
    return obj_type in PROJECTILES


def is_hulk(obj_type: str) -> bool:
    """Check if object is a Hulk."""
    return obj_type == HULK


def is_obstacle(obj_type: str) -> bool:
    """Check if object is an obstacle (Electrode)."""
    return obj_type == OBSTACLE


def is_dangerous(obj_type: str) -> bool:
    """Check if object is dangerous (enemy, projectile, hulk, or obstacle)."""
    return (is_enemy(obj_type) or is_chase_enemy(obj_type) or
            is_priority_enemy(obj_type) or is_projectile(obj_type) or
            is_hulk(obj_type) or is_obstacle(obj_type))


def is_player(obj_type: str) -> bool:
    """Check if object is the player."""
    return obj_type == PLAYER


def is_bullet(obj_type: str) -> bool:
    """Check if object is a player bullet."""
    return obj_type == BULLET


def should_avoid(obj_type: str) -> bool:
    """Check if object should be avoided."""
    return is_dangerous(obj_type)


def should_shoot(obj_type: str) -> bool:
    """Check if object should be shot at (everything except Hulks, obstacles we avoid)."""
    return is_dangerous(obj_type) and not is_hulk(obj_type)
