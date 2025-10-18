"""
Geometry and spatial calculations for Robotron AI.

This module provides functions for distance calculations, direction determination,
and coordinate transformations.
"""

import math
from typing import List, Tuple

from ..config.constants import (
    X_POS, Y_POS, DISTANCE, X_DISTANCE, Y_DISTANCE,
    UP, DOWN, LEFT, RIGHT, UP_LEFT, UP_RIGHT, DOWN_LEFT, DOWN_RIGHT, STAY
)


def get_distance(player_location: List[float], obj_x: float, obj_y: float) -> List[float]:
    """
    Calculate distance between player and object.

    Args:
        player_location: [x, y] coordinates of player
        obj_x: x coordinate of object
        obj_y: y coordinate of object

    Returns:
        [distance, x_distance, y_distance] where distances are signed
    """
    p_x = player_location[X_POS]
    p_y = player_location[Y_POS]

    x_distance = obj_x - p_x
    y_distance = obj_y - p_y

    # Handle special cases for efficiency
    if x_distance == 0:
        return [abs(y_distance), x_distance, y_distance]
    if y_distance == 0:
        return [abs(x_distance), x_distance, y_distance]

    # Skip math for diagonal adjacent case
    if abs(x_distance) == 1 and abs(y_distance) == 1:
        return [1, x_distance, y_distance]

    # Calculate Euclidean distance
    abs_distance = int(math.sqrt(x_distance**2 + y_distance**2))
    return [abs_distance, x_distance, y_distance]


def get_fire_direction(target_distance_data: List[float]) -> int:
    """
    Calculate firing direction based on target position.

    Args:
        target_distance_data: [distance, x_distance, y_distance] from target

    Returns:
        Joystick direction constant (0-8)
    """
    x_distance = target_distance_data[X_DISTANCE]
    y_distance = target_distance_data[Y_DISTANCE]

    # Handle cardinal directions
    if x_distance == 0:
        return UP if y_distance >= 0 else DOWN
    if y_distance == 0:
        return RIGHT if x_distance >= 0 else LEFT

    # Calculate angle and convert to 8-directional
    radians = math.atan2(y_distance, x_distance)

    # Convert radians to 8-directional joystick
    # Each direction covers 45 degrees (π/4 radians)
    angle_45 = math.pi / 4

    if radians >= -angle_45/2 and radians < angle_45/2:
        return RIGHT
    elif radians >= angle_45/2 and radians < 3*angle_45/2:
        return UP_RIGHT
    elif radians >= 3*angle_45/2 and radians < 5*angle_45/2:
        return UP
    elif radians >= 5*angle_45/2 and radians < 7*angle_45/2:
        return UP_LEFT
    elif radians >= 7*angle_45/2 or radians < -7*angle_45/2:
        return LEFT
    elif radians >= -7*angle_45/2 and radians < -5*angle_45/2:
        return DOWN_LEFT
    elif radians >= -5*angle_45/2 and radians < -3*angle_45/2:
        return DOWN
    elif radians >= -3*angle_45/2 and radians < -angle_45/2:
        return DOWN_RIGHT
    else:
        return RIGHT


def direction_compensate(change: int, direction: int) -> int:
    """
    Calculate relative direction with wraparound.

    Args:
        change: Direction change (-7 to 7)
        direction: Base direction (1-8)

    Returns:
        New direction (1-8) with wraparound
    """
    if change < -7:
        raise ValueError("Change must be >= -7")

    comp = direction + change
    if comp == 0:
        return 8
    elif comp < 0:
        return comp + 8
    else:
        comp %= 8
        return 8 if comp == 0 else comp
