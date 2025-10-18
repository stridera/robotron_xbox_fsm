"""
Pathfinding and navigation logic for Robotron AI.

This module handles obstacle avoidance, wall collision detection,
and path planning around dangerous objects.
"""

from typing import List, Optional
from ..config.constants import (
    X_POS, Y_POS, TYPE, DISTANCE, X_DISTANCE, Y_DISTANCE,
    UP, DOWN, LEFT, RIGHT, UP_LEFT, UP_RIGHT, DOWN_LEFT, DOWN_RIGHT, STAY,
    TOWARD, AWAY, ADJACENT, INVALID,
    ADJ_LEFT, ADJ_RIGHT, ADJ_TOP, ADJ_BOTTOM,
    CENTER_X, CENTER_Y, ADJACENT_DISTANCE,
    PATHFINDING_STEP_SIZE
)
from ..config.settings import DEBUG_LEVEL, DEBUG_HIGH, DEBUG_MED, DEBUG_LOW
from ..game.geometry import get_distance, get_fire_direction


def get_move_direction(
    target_distance_data: List[float],
    move_directive: int,
    player_location: List[float],
    all_obstacles: Optional[List] = None
) -> int:
    """
    Calculate movement direction based on target position and movement directive.

    Args:
        target_distance_data: [distance, x_distance, y_distance] from target
        move_directive: TOWARD, AWAY, or ADJACENT
        player_location: [x, y] coordinates of player
        all_obstacles: Optional list of obstacles for collision detection

    Returns:
        Joystick direction constant (0-8)
    """
    if move_directive == ADJACENT:
        # For adjacent movement, use the direction data directly
        move_direction = target_distance_data
    else:
        # Calculate direction to target
        move_direction = get_fire_direction(target_distance_data)

    # Reverse direction if moving away
    if move_directive == AWAY:
        move_direction = (move_direction + 4) % 8
        if move_direction == 0:
            move_direction = 8

    # Apply wall collision handling
    return handle_wall_collisions(move_direction, player_location, all_obstacles)


def handle_wall_collisions(
    move_direction: int,
    player_location: List[float],
    all_obstacles: Optional[List] = None
) -> int:
    """
    Handle wall collision detection and direction adjustment.

    Args:
        move_direction: Desired movement direction
        player_location: Current player position [x, y]
        all_obstacles: Optional list of obstacles to avoid

    Returns:
        Adjusted movement direction
    """
    player_x = player_location[X_POS]
    player_y = player_location[Y_POS]

    # Left wall collision
    if player_x <= ADJ_LEFT:
        move_direction = _handle_left_wall(move_direction, player_x, player_y, all_obstacles)

    # Right wall collision
    elif player_x >= ADJ_RIGHT:
        move_direction = _handle_right_wall(move_direction, player_x, player_y, all_obstacles)

    # Top wall collision
    if player_y >= ADJ_TOP:
        move_direction = _handle_top_wall(move_direction, player_x, player_y, all_obstacles)

    # Bottom wall collision
    if player_y <= ADJ_BOTTOM:
        move_direction = _handle_bottom_wall(move_direction, player_x, player_y, all_obstacles)

    return move_direction


def has_adjacent_threat_in_direction(
    direction: int,
    player_location: List[float],
    all_obstacles: Optional[List]
) -> bool:
    """
    Check if there's a threat within ADJACENT_DISTANCE in the given direction.

    Args:
        direction: Direction to check (1-8)
        player_location: Current player position [x, y]
        all_obstacles: List of all obstacles (dangerous objects and others to avoid)

    Returns:
        True if there's an adjacent threat in this direction
    """
    if all_obstacles is None:
        return False

    for obj in all_obstacles:
        # Only consider actual threats
        from ..game.entities import is_dangerous
        if is_dangerous(obj[TYPE]):
            obj_distance = get_distance(player_location, obj[X_POS], obj[Y_POS])

            # Check if object is within adjacent distance
            if obj_distance[DISTANCE] <= ADJACENT_DISTANCE:
                # Check if object is roughly in this direction
                obj_direction = get_fire_direction(obj_distance)
                if obj_direction == direction:
                    if DEBUG_LEVEL >= DEBUG_HIGH:
                        print(f"There is a threat {obj[TYPE]} in direction {direction} "
                              f"within ADJACENT_DISTANCE: {obj_distance[DISTANCE]}")
                    return True

    return False


def _handle_left_wall(
    move_direction: int,
    player_x: int,
    player_y: int,
    all_obstacles: Optional[List] = None
) -> int:
    """Handle left wall collision."""
    if DEBUG_LEVEL >= DEBUG_MED:
        print(f"LEFT WALL {ADJ_LEFT} playerX {player_x} playerY {player_y}")

    player_location = [player_x, player_y]

    if player_y >= ADJ_TOP:  # Top-left corner
        if move_direction in [LEFT, UP_LEFT]:
            if not has_adjacent_threat_in_direction(DOWN, player_location, all_obstacles):
                return DOWN
            elif not has_adjacent_threat_in_direction(RIGHT, player_location, all_obstacles):
                return RIGHT
            else:
                return STAY
        elif move_direction in [UP, UP_RIGHT]:
            if not has_adjacent_threat_in_direction(RIGHT, player_location, all_obstacles):
                return RIGHT
            elif not has_adjacent_threat_in_direction(DOWN, player_location, all_obstacles):
                return DOWN
            else:
                return STAY
    elif player_y <= ADJ_BOTTOM:  # Bottom-left corner
        if move_direction in [LEFT, DOWN_LEFT]:
            if not has_adjacent_threat_in_direction(UP, player_location, all_obstacles):
                return UP
            elif not has_adjacent_threat_in_direction(RIGHT, player_location, all_obstacles):
                return RIGHT
            else:
                return STAY
        elif move_direction in [DOWN, DOWN_RIGHT]:
            if not has_adjacent_threat_in_direction(RIGHT, player_location, all_obstacles):
                return RIGHT
            elif not has_adjacent_threat_in_direction(UP, player_location, all_obstacles):
                return UP
            else:
                return STAY
    elif move_direction == UP_LEFT:
        if not has_adjacent_threat_in_direction(UP, player_location, all_obstacles):
            return UP
        elif not has_adjacent_threat_in_direction(DOWN, player_location, all_obstacles):
            return DOWN
        else:
            return STAY
    elif move_direction == DOWN_LEFT:
        if not has_adjacent_threat_in_direction(DOWN, player_location, all_obstacles):
            return DOWN
        elif not has_adjacent_threat_in_direction(UP, player_location, all_obstacles):
            return UP
        else:
            return STAY
    elif move_direction == LEFT:
        preferred_direction = UP if player_y < CENTER_Y else DOWN
        alternative_direction = DOWN if player_y < CENTER_Y else UP

        if not has_adjacent_threat_in_direction(preferred_direction, player_location, all_obstacles):
            return preferred_direction
        elif not has_adjacent_threat_in_direction(alternative_direction, player_location, all_obstacles):
            return alternative_direction
        else:
            return STAY

    return move_direction


def _handle_right_wall(
    move_direction: int,
    player_x: int,
    player_y: int,
    all_obstacles: Optional[List] = None
) -> int:
    """Handle right wall collision."""
    if DEBUG_LEVEL >= DEBUG_MED:
        print(f"RIGHT WALL {ADJ_RIGHT} playerX {player_x} playerY {player_y}")

    player_location = [player_x, player_y]

    if player_y >= ADJ_TOP:  # Top-right corner
        if move_direction in [RIGHT, UP_RIGHT]:
            if not has_adjacent_threat_in_direction(DOWN, player_location, all_obstacles):
                return DOWN
            elif not has_adjacent_threat_in_direction(LEFT, player_location, all_obstacles):
                return LEFT
            else:
                return STAY
        elif move_direction in [UP, UP_LEFT]:
            if not has_adjacent_threat_in_direction(LEFT, player_location, all_obstacles):
                return LEFT
            elif not has_adjacent_threat_in_direction(DOWN, player_location, all_obstacles):
                return DOWN
            else:
                return STAY
    elif player_y <= ADJ_BOTTOM:  # Bottom-right corner
        if move_direction in [RIGHT, DOWN_RIGHT]:
            if not has_adjacent_threat_in_direction(UP, player_location, all_obstacles):
                return UP
            elif not has_adjacent_threat_in_direction(LEFT, player_location, all_obstacles):
                return LEFT
            else:
                return STAY
        elif move_direction in [DOWN, DOWN_LEFT]:
            if not has_adjacent_threat_in_direction(LEFT, player_location, all_obstacles):
                return LEFT
            elif not has_adjacent_threat_in_direction(UP, player_location, all_obstacles):
                return UP
            else:
                return STAY
    elif move_direction == UP_RIGHT:
        if not has_adjacent_threat_in_direction(UP, player_location, all_obstacles):
            return UP
        elif not has_adjacent_threat_in_direction(DOWN, player_location, all_obstacles):
            return DOWN
        else:
            return STAY
    elif move_direction == DOWN_RIGHT:
        if not has_adjacent_threat_in_direction(DOWN, player_location, all_obstacles):
            return DOWN
        elif not has_adjacent_threat_in_direction(UP, player_location, all_obstacles):
            return UP
        else:
            return STAY
    elif move_direction == RIGHT:
        preferred_direction = UP if player_y < CENTER_Y else DOWN
        alternative_direction = DOWN if player_y < CENTER_Y else UP

        if not has_adjacent_threat_in_direction(preferred_direction, player_location, all_obstacles):
            return preferred_direction
        elif not has_adjacent_threat_in_direction(alternative_direction, player_location, all_obstacles):
            return alternative_direction
        else:
            return STAY

    return move_direction


def _handle_top_wall(
    move_direction: int,
    player_x: int,
    player_y: int,
    all_obstacles: Optional[List] = None
) -> int:
    """Handle top wall collision."""
    if DEBUG_LEVEL >= DEBUG_MED:
        print(f"TOP WALL {ADJ_TOP} playerX {player_x} playerY {player_y}")

    player_location = [player_x, player_y]

    if move_direction == UP_RIGHT:
        if not has_adjacent_threat_in_direction(RIGHT, player_location, all_obstacles):
            return RIGHT
        elif not has_adjacent_threat_in_direction(LEFT, player_location, all_obstacles):
            return LEFT
        else:
            return STAY
    elif move_direction == UP_LEFT:
        if not has_adjacent_threat_in_direction(LEFT, player_location, all_obstacles):
            return LEFT
        elif not has_adjacent_threat_in_direction(RIGHT, player_location, all_obstacles):
            return RIGHT
        else:
            return STAY
    elif move_direction == UP:
        preferred_direction = RIGHT if player_x < CENTER_X else LEFT
        alternative_direction = LEFT if player_x < CENTER_X else RIGHT

        if not has_adjacent_threat_in_direction(preferred_direction, player_location, all_obstacles):
            return preferred_direction
        elif not has_adjacent_threat_in_direction(alternative_direction, player_location, all_obstacles):
            return alternative_direction
        else:
            return STAY

    return move_direction


def _handle_bottom_wall(
    move_direction: int,
    player_x: int,
    player_y: int,
    all_obstacles: Optional[List] = None
) -> int:
    """Handle bottom wall collision."""
    if DEBUG_LEVEL >= DEBUG_MED:
        print(f"BOTTOM WALL {ADJ_BOTTOM} playerX {player_x} playerY {player_y}")

    player_location = [player_x, player_y]

    if move_direction == DOWN_RIGHT:
        if not has_adjacent_threat_in_direction(RIGHT, player_location, all_obstacles):
            return RIGHT
        elif not has_adjacent_threat_in_direction(LEFT, player_location, all_obstacles):
            return LEFT
        else:
            return STAY
    elif move_direction == DOWN_LEFT:
        if not has_adjacent_threat_in_direction(LEFT, player_location, all_obstacles):
            return LEFT
        elif not has_adjacent_threat_in_direction(RIGHT, player_location, all_obstacles):
            return RIGHT
        else:
            return STAY
    elif move_direction == DOWN:
        preferred_direction = RIGHT if player_x < CENTER_X else LEFT
        alternative_direction = LEFT if player_x < CENTER_X else RIGHT

        if not has_adjacent_threat_in_direction(preferred_direction, player_location, all_obstacles):
            return preferred_direction
        elif not has_adjacent_threat_in_direction(alternative_direction, player_location, all_obstacles):
            return alternative_direction
        else:
            return STAY

    return move_direction


def find_path_around_obstacles(
    player_pos: List[float],
    target_pos: List[float],
    obstacles: List
) -> int:
    """
    Find a path around obstacles to reach target.

    Args:
        player_pos: Current player position [x, y]
        target_pos: Target position [x, y, type, confidence]
        obstacles: List of obstacle objects

    Returns:
        Movement direction to take, or INVALID if no clear path
    """
    target_distance = get_distance(player_pos, target_pos[X_POS], target_pos[Y_POS])
    direct_direction = get_fire_direction(target_distance)

    # Check if direct path is clear
    if is_path_clear(player_pos, target_pos, obstacles, direct_direction):
        return direct_direction

    # Try alternative directions around obstacles
    alternative_directions = [
        (direct_direction + 1) % 8,  # Clockwise
        (direct_direction - 1) % 8,  # Counter-clockwise
        (direct_direction + 2) % 8,  # Further clockwise
        (direct_direction - 2) % 8,  # Further counter-clockwise
    ]

    for direction in alternative_directions:
        if direction == 0:
            direction = 8

        # Check if this direction provides a clearer path
        if is_path_clear(player_pos, target_pos, obstacles, direction):
            return direction

    return INVALID


def is_path_clear(
    player_pos: List[float],
    target_pos: List[float],
    obstacles: List,
    direction: int
) -> bool:
    """
    Check if path in given direction is clear of obstacles.

    Args:
        player_pos: Current player position [x, y]
        target_pos: Target position [x, y, type, confidence]
        obstacles: List of obstacle objects
        direction: Direction to check

    Returns:
        True if path is clear
    """
    # Calculate a point along the path
    step_x = player_pos[X_POS]
    step_y = player_pos[Y_POS]

    # Move one step in the direction
    if direction == RIGHT:
        step_x += PATHFINDING_STEP_SIZE
    elif direction == UP_RIGHT:
        step_x += PATHFINDING_STEP_SIZE
        step_y += PATHFINDING_STEP_SIZE
    elif direction == UP:
        step_y += PATHFINDING_STEP_SIZE
    elif direction == UP_LEFT:
        step_x -= PATHFINDING_STEP_SIZE
        step_y += PATHFINDING_STEP_SIZE
    elif direction == LEFT:
        step_x -= PATHFINDING_STEP_SIZE
    elif direction == DOWN_LEFT:
        step_x -= PATHFINDING_STEP_SIZE
        step_y -= PATHFINDING_STEP_SIZE
    elif direction == DOWN:
        step_y -= PATHFINDING_STEP_SIZE
    elif direction == DOWN_RIGHT:
        step_x += PATHFINDING_STEP_SIZE
        step_y -= PATHFINDING_STEP_SIZE

    if DEBUG_LEVEL >= DEBUG_HIGH:
        print(f"Checking path in direction {direction} from {player_pos} to {step_x}, {step_y}")

    # Check if any obstacles are too close to this path point
    for obstacle in obstacles:
        obs_distance = get_distance([step_x, step_y], obstacle[X_POS], obstacle[Y_POS])
        if obs_distance[DISTANCE] < 60:  # Obstacle too close to path
            return False

    return True
