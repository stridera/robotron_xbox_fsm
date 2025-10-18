"""
Threat assessment and motion tracking for Robotron AI.

This module handles threat evaluation, motion detection, and safety analysis
for making intelligent decisions about dangerous objects.
"""

from typing import List, Dict, Optional
from ..config.constants import (
    X_POS, Y_POS, TYPE, SCORE, THREAT_LEVEL, DISTANCE,
    MOTION_HISTORY_SIZE, VERY_CLOSE_ENEMY_DISTANCE,
    CIVILIAN_SAFETY_DISTANCE, SPHEROID_QUARK_PRIORITY_DISTANCE,
    ADJACENT_DISTANCE, INVALID
)
from ..config.settings import motion_history, DEBUG_LEVEL, DEBUG_LOW, DEBUG_HIGH
from ..game.geometry import get_distance, get_fire_direction
from ..game.entities import (
    is_projectile, is_priority_enemy, is_chase_enemy,
    is_enemy, is_hulk, is_obstacle, is_civilian
)


def calculate_object_velocity(obj_id: str, current_pos: List, motion_hist: List) -> float:
    """
    Calculate velocity of an object based on motion history.

    Args:
        obj_id: Unique identifier for the object
        current_pos: Current position [x, y, type, confidence]
        motion_hist: List of previous frame data

    Returns:
        Velocity in pixels per frame
    """
    if len(motion_hist) < 2:
        return 0.0

    # Find the object in previous frames
    frames_back = 0
    for frame_data in reversed(motion_hist[-3:]):  # Check last 3 frames
        frames_back += 1
        for prev_obj in frame_data:
            if (prev_obj[TYPE] == current_pos[TYPE] and
                get_distance(current_pos, prev_obj[X_POS], prev_obj[Y_POS])[DISTANCE] < 20):
                distance = get_distance(current_pos, prev_obj[X_POS], prev_obj[Y_POS])
                # Divide by number of frames back to get velocity per frame
                if distance[DISTANCE] > 15:
                    print(f"Object {current_pos[TYPE]} was {distance[DISTANCE]} "
                          f"away {frames_back} frames ago")
                return distance[DISTANCE] / frames_back

    return 0.0


def assess_threat_level(obj_type: str, distance: float, velocity: float = 0.0) -> float:
    """
    Assess threat level of an object based on type, distance, and velocity.

    Args:
        obj_type: Type of object
        distance: Distance to object
        velocity: Velocity of object (pixels per frame)

    Returns:
        Threat level (0.0 to 10.0, higher = more dangerous)
    """
    base_threat = 0.0

    # Base threat by object type
    if is_projectile(obj_type):
        base_threat = 8.0
    elif is_priority_enemy(obj_type):
        base_threat = 7.0
    elif is_chase_enemy(obj_type):
        base_threat = 6.0
    elif is_enemy(obj_type):
        base_threat = 4.0
    elif is_hulk(obj_type):
        base_threat = 1.0  # Hulks should not be shot at
    elif is_obstacle(obj_type):
        base_threat = 2.0
    elif is_civilian(obj_type):
        base_threat = -2.0  # Negative threat (good to approach)

    # Distance modifier (closer = more threatening)
    if distance > 0 and distance < VERY_CLOSE_ENEMY_DISTANCE:
        distance_modifier = max(0.1, 100.0 / distance)
    else:
        distance_modifier = 10.0

    # Velocity modifier (faster = more threatening)
    velocity_modifier = 1.0 + (velocity * 0.1)

    threat_level = base_threat * distance_modifier * velocity_modifier

    return min(10.0, max(-5.0, threat_level))


def update_motion_history(object_list: List):
    """
    Update motion history with current frame data.

    Args:
        object_list: Current frame's detected objects
    """
    global motion_history

    # Add current frame to history
    motion_history.append(object_list.copy())

    # Keep only recent history
    if len(motion_history) > MOTION_HISTORY_SIZE:
        motion_history.pop(0)


def has_very_close_enemy(player_pos: List[float], all_objects: List) -> bool:
    """
    Check if there's a very close enemy that should take priority.

    Args:
        player_pos: Current player position
        all_objects: List of all detected objects

    Returns:
        True if there's a very close enemy
    """
    for obj in all_objects:
        if (is_projectile(obj[TYPE]) or is_priority_enemy(obj[TYPE]) or
            is_chase_enemy(obj[TYPE]) or is_enemy(obj[TYPE]) or
            is_hulk(obj[TYPE]) or is_obstacle(obj[TYPE])):
            obj_distance = get_distance(player_pos, obj[X_POS], obj[Y_POS])
            if obj_distance[DISTANCE] < VERY_CLOSE_ENEMY_DISTANCE:
                print(f"Very close enemy found at {obj[X_POS]}, {obj[Y_POS]} "
                      f"of type {obj[TYPE]} at distance {obj_distance[DISTANCE]}")
                return True
    return False


def is_safe_to_rescue_civilian(civilian: List, player_pos: List[float], all_objects: List) -> bool:
    """
    Check if it's safe to rescue a civilian with aggressive criteria.

    Args:
        civilian: Civilian object to rescue
        player_pos: Current player position
        all_objects: List of all detected objects

    Returns:
        True if safe to rescue civilian
    """
    civilian_distance = get_distance(player_pos, civilian[X_POS], civilian[Y_POS])

    # Check for very close dangerous objects that would block rescue
    for obj in all_objects:
        if (is_projectile(obj[TYPE]) or is_enemy(obj[TYPE]) or
            is_priority_enemy(obj[TYPE])):
            obj_distance = get_distance(player_pos, obj[X_POS], obj[Y_POS])

            # If dangerous object is very close, it's not safe
            if obj_distance[DISTANCE] < CIVILIAN_SAFETY_DISTANCE:
                return False

            # If dangerous object is between player and civilian, it's not safe
            if obj_distance[DISTANCE] < civilian_distance[DISTANCE] * 0.7:
                return False

    return True


def evaluate_direction_safety(
    direction: int,
    player_location: List[float],
    surroundings: List,
    dangerous_objects: List,
    civilians: List
) -> Dict:
    """
    Evaluate the safety of moving in a given direction.

    Args:
        direction: Direction to evaluate (1-8)
        player_location: Current player position [x, y]
        surroundings: Array of nearest objects in each direction
        dangerous_objects: List of dangerous objects
        civilians: List of civilian objects

    Returns:
        Dictionary with safety score and details
    """
    from ..config.constants import SURROUNDING_DISTANCE, SURROUNDING_OBJECT
    from ..game.entities import is_dangerous

    safety_score = 0.0
    threats_in_direction = []
    civilians_in_direction = []

    # Check if there's an object in this direction
    if (direction < len(surroundings) and
        surroundings[direction] != INVALID and
        surroundings[direction][SURROUNDING_DISTANCE] != INVALID):

        obj_distance = surroundings[direction][SURROUNDING_DISTANCE]
        obj = surroundings[direction][SURROUNDING_OBJECT]

        # Check if it's a threat
        if is_dangerous(obj[TYPE]):
            threat_level = assess_threat_level(obj[TYPE], obj_distance, 0)
            safety_score -= threat_level * (1.0 / max(obj_distance, 1))
            threats_in_direction.append({
                'type': obj[TYPE],
                'distance': obj_distance,
                'threat_level': threat_level
            })
        elif is_civilian(obj[TYPE]):
            safety_score += 2.0 * (1.0 / max(obj_distance, 1))
            civilians_in_direction.append({
                'type': obj[TYPE],
                'distance': obj_distance
            })

    # Check all dangerous objects for proximity to this direction
    for danger in dangerous_objects:
        if len(danger) >= 5:  # Has threat_level
            obj_x, obj_y, obj_type, obj_score, threat_level = danger
            danger_distance = get_distance(player_location, obj_x, obj_y)

            # Check if this object is roughly in the direction we're considering
            direction_vector = get_fire_direction(danger_distance)
            if direction_vector == direction or abs(direction_vector - direction) <= 1:
                safety_score -= threat_level * (1.0 / max(danger_distance[DISTANCE], 1))
                threats_in_direction.append({
                    'type': obj_type,
                    'distance': danger_distance[DISTANCE],
                    'threat_level': threat_level
                })

    return {
        'safety_score': safety_score,
        'threats': threats_in_direction,
        'civilians': civilians_in_direction,
        'direction': direction
    }


def find_safest_direction(
    player_location: List[float],
    surroundings: List,
    all_obstacles: List,
    civilians: List
) -> int:
    """
    Find the safest direction to move by evaluating all 8 directions.

    Args:
        player_location: Current player position [x, y]
        surroundings: Array of nearest objects in each direction
        all_obstacles: List of all obstacles
        civilians: List of civilian objects

    Returns:
        Best direction to move (1-8) or INVALID if no safe direction
    """
    from ..ai.pathfinding import has_adjacent_threat_in_direction

    best_direction = INVALID
    best_safety_score = float('-inf')
    safe_directions = []

    # First pass: find directions without adjacent threats
    for direction in range(1, 9):
        if not has_adjacent_threat_in_direction(direction, player_location, all_obstacles):
            safe_directions.append(direction)
        else:
            if DEBUG_LEVEL >= DEBUG_HIGH:
                print(f"There is a threat in direction {direction} within ADJACENT_DISTANCE")

    # If no safe directions (surrounded by adjacent threats), return INVALID
    if not safe_directions:
        if DEBUG_LEVEL >= DEBUG_LOW:
            print("Player surrounded by adjacent threats - no safe movement direction")
        return INVALID

    # Evaluate only safe directions
    for direction in safe_directions:
        safety_data = evaluate_direction_safety(
            direction, player_location, surroundings, all_obstacles, civilians
        )

        if DEBUG_LEVEL >= DEBUG_HIGH:
            print(f"Direction {direction}: safety={safety_data['safety_score']:.2f}, "
                  f"threats={len(safety_data['threats'])}, "
                  f"civilians={len(safety_data['civilians'])}")

        if safety_data['safety_score'] > best_safety_score:
            best_safety_score = safety_data['safety_score']
            best_direction = direction

    # If all safe directions are still dangerous, choose the least dangerous one
    if best_safety_score < -5.0:
        if DEBUG_LEVEL >= DEBUG_LOW:
            print(f"All safe directions dangerous (best score: {best_safety_score:.2f}), "
                  f"choosing least dangerous")

    return best_direction


def find_best_escape_fire_direction(player_location: List[float], dangerous_objects: List) -> int:
    """
    Find the best direction to fire when surrounded by adjacent threats.

    Args:
        player_location: Current player position [x, y]
        dangerous_objects: List of dangerous objects

    Returns:
        Best firing direction (1-8) or STAY if no clear target
    """
    from ..config.constants import STAY

    direction_threat_count = [0] * 9  # Index 0 unused, directions 1-8
    direction_weakest_threat = [None] * 9

    # Count threats in each direction and find weakest threat per direction
    for obj in dangerous_objects:
        obj_distance = get_distance(player_location, obj[X_POS], obj[Y_POS])

        if obj_distance[DISTANCE] <= ADJACENT_DISTANCE:
            obj_direction = get_fire_direction(obj_distance)
            direction_threat_count[obj_direction] += 1

            # Track weakest threat in this direction
            if (direction_weakest_threat[obj_direction] is None or
                obj[THREAT_LEVEL] < direction_weakest_threat[obj_direction][THREAT_LEVEL]):
                direction_weakest_threat[obj_direction] = obj

    # Find direction with fewest threats
    min_threats = min(direction_threat_count[1:9])
    best_directions = [i for i in range(1, 9) if direction_threat_count[i] == min_threats]

    if not best_directions:
        return STAY

    # If multiple directions have same threat count, choose one with weakest threat
    if len(best_directions) > 1:
        weakest_threat_level = float('inf')
        best_direction = best_directions[0]

        for direction in best_directions:
            if (direction_weakest_threat[direction] is not None and
                direction_weakest_threat[direction][THREAT_LEVEL] < weakest_threat_level):
                weakest_threat_level = direction_weakest_threat[direction][THREAT_LEVEL]
                best_direction = direction

        return best_direction

    return best_directions[0]
