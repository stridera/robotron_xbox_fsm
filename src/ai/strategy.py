"""
High-level AI strategies for Robotron AI.

This module contains functions for strategic decision-making such as
civilian rescue, enemy targeting, and positioning.
"""

from typing import List, Optional
from ..config.constants import (
    X_POS, Y_POS, TYPE, DISTANCE, INVALID,
    SPHEROID_QUARK_PRIORITY_DISTANCE, SPHEROID_QUARK_CHASE_DISTANCE,
    CIVILIAN_PURSUIT_DISTANCE, POSITIONING_TOLERANCE,
    SURROUNDING_DISTANCE, SURROUNDING_OBJECT
)
from ..config.settings import DEBUG_LEVEL, DEBUG_LOW, DEBUG_HIGH
from ..game.geometry import get_distance, get_fire_direction
from ..game.entities import is_chase_enemy, is_civilian, is_hulk
from ..ai.threat_assessment import is_safe_to_rescue_civilian
from ..ai.pathfinding import find_path_around_obstacles


def find_priority_spheroid_quark(dangerous_objects: List, player_pos: List[float]) -> List:
    """
    Find the closest Spheroid or Quark for aggressive targeting.

    Args:
        dangerous_objects: List of dangerous objects
        player_pos: Current player position

    Returns:
        Closest Spheroid or Quark within priority distance, or INVALID
    """
    closest_spheroid_quark = INVALID
    closest_distance = float('inf')

    for obj in dangerous_objects:
        if is_chase_enemy(obj[TYPE]):  # Spheroids and Quarks
            obj_distance = get_distance(player_pos, obj[X_POS], obj[Y_POS])

            if (obj_distance[DISTANCE] < SPHEROID_QUARK_PRIORITY_DISTANCE and
                obj_distance[DISTANCE] < closest_distance):
                closest_distance = obj_distance[DISTANCE]
                closest_spheroid_quark = obj

    return closest_spheroid_quark


def find_spheroid_quark_to_chase(
    dangerous_objects: List,
    player_pos: List[float],
    surroundings: List
) -> List:
    """
    Find a Spheroid or Quark to chase for better positioning.

    Args:
        dangerous_objects: List of dangerous objects
        player_pos: Current player position
        surroundings: List of surrounding objects in each direction

    Returns:
        Spheroid or Quark to chase, or INVALID
    """
    for obj in dangerous_objects:
        if is_chase_enemy(obj[TYPE]):  # Spheroids and Quarks
            obj_distance = get_distance(player_pos, obj[X_POS], obj[Y_POS])

            # If within chase distance and not in good shooting position
            if (obj_distance[DISTANCE] < SPHEROID_QUARK_CHASE_DISTANCE and
                not is_good_shooting_position(player_pos, obj, surroundings)):
                return obj

    return INVALID


def is_good_shooting_position(player_pos: List[float], target_pos: List, surroundings: List) -> bool:
    """
    Check if player is in a good position to shoot at target.

    Args:
        player_pos: Current player position [x, y]
        target_pos: Target position [x, y, type, confidence]
        surroundings: List of surrounding objects in each direction

    Returns:
        True if in good shooting position and no obstacles in shooting direction
    """
    distance_data = get_distance(player_pos, target_pos[X_POS], target_pos[Y_POS])
    x_dist = abs(distance_data[1])  # X_DISTANCE
    y_dist = abs(distance_data[2])  # Y_DISTANCE

    # Check if aligned horizontally, vertically, or diagonally
    is_aligned = False
    if x_dist < POSITIONING_TOLERANCE:  # Vertical alignment
        is_aligned = True
    if y_dist < POSITIONING_TOLERANCE:  # Horizontal alignment
        is_aligned = True
    if abs(x_dist - y_dist) < POSITIONING_TOLERANCE:  # Diagonal alignment
        is_aligned = True

    if not is_aligned:
        return False

    # Get the direction to the target
    target_direction = get_fire_direction(distance_data)

    # Check if there are any obstacles in the shooting direction
    if (target_direction < len(surroundings) and
        surroundings[target_direction] != INVALID and
        surroundings[target_direction][SURROUNDING_DISTANCE] != INVALID):

        obstacle_obj = surroundings[target_direction][SURROUNDING_OBJECT]

        # If the obstacle is the same as the target, it's fine to shoot
        if (obstacle_obj[X_POS] == target_pos[X_POS] and
            obstacle_obj[Y_POS] == target_pos[Y_POS] and
            obstacle_obj[TYPE] == target_pos[TYPE]):
            return True

        obstacle_type = obstacle_obj[TYPE]

        # If there's anything other than FAMILY members or BULLET in shooting direction
        from ..config.constants import BULLET
        if not is_civilian(obstacle_type) and obstacle_type != BULLET:
            return False

    return True


def find_best_civilian_to_rescue(civilians: List, player_pos: List[float], all_objects: List) -> List:
    """
    Find the best civilian to rescue based on safety and proximity.

    Args:
        civilians: List of civilian objects
        player_pos: Current player position
        all_objects: List of all detected objects

    Returns:
        Best civilian to rescue or INVALID
    """
    if not civilians:
        return INVALID

    best_civilian = INVALID
    best_score = float('inf')

    for civilian in civilians:
        distance = get_distance(player_pos, civilian[X_POS], civilian[Y_POS])

        # Check if path is reasonably safe
        if is_safe_to_rescue_civilian(civilian, player_pos, all_objects):
            # Score based on distance (closer is better)
            score = distance[DISTANCE]

            if score < best_score:
                best_score = score
                best_civilian = civilian

    return best_civilian


def find_best_civilian_to_pursue(civilians: List, player_pos: List[float], all_obstacles: List) -> List:
    """
    Find the best civilian to pursue with pathfinding around obstacles.

    Args:
        civilians: List of civilian objects
        player_pos: Current player position
        all_obstacles: List of all detected objects

    Returns:
        Best civilian to pursue or INVALID
    """
    if not civilians:
        if DEBUG_LEVEL >= DEBUG_HIGH:
            print("No civilians in list to find_best_civilian_to_pursue")
        return INVALID

    best_civilian = INVALID
    best_score = float('inf')

    for civilian in civilians:
        distance = get_distance(player_pos, civilian[X_POS], civilian[Y_POS])

        # Only consider civilians within pursuit distance
        if distance[DISTANCE] < CIVILIAN_PURSUIT_DISTANCE:
            # Check if there's a path to this civilian
            path_direction = find_path_around_obstacles(player_pos, civilian, all_obstacles)

            if path_direction != INVALID:
                # Score based on distance and path complexity
                score = distance[DISTANCE]

                if score < best_score:
                    best_score = score
                    best_civilian = civilian

    return best_civilian


def categorize_objects(object_list: List, player_location: List[float]) -> dict:
    """
    Categorize all detected objects for decision making.

    Args:
        object_list: List of detected objects
        player_location: Current player position

    Returns:
        Dictionary with categorized objects and tracking data
    """
    from ..config.constants import (
        THREAT_LEVEL, CLOSE_FIRE_PRIORITY_ENEMY, CLOSE_FIRE_CHASE_ENEMY,
        CLOSE_FIRE_ENEMY, CLOSE_FIRE_PROJECTILE
    )
    from ..game.entities import is_projectile, is_priority_enemy, is_enemy
    from ..ai.threat_assessment import assess_threat_level, calculate_object_velocity
    from ..config.settings import motion_history

    result = {
        'civilians': [],
        'dangerous_objects': [],
        'all_obstacles': [],
        'highest_threat': 0.0,
        'highest_threat_object': INVALID,
        'closest_projectile': INVALID,
        'closest_projectile_distance': float('inf'),
        'closest_chase_enemy': INVALID,
        'closest_chase_enemy_distance': float('inf'),
        'closest_priority_enemy': INVALID,
        'closest_priority_enemy_distance': float('inf'),
        'closest_enemy': INVALID,
        'closest_enemy_distance': float('inf'),
        'closest_enemy_distance_data': INVALID,
        'closest_hulk': INVALID,
        'closest_hulk_distance': float('inf'),
        'closest_hulk_distance_data': INVALID,
    }

    for obj in object_list:
        objX, objY, objType, objScore = obj

        # Calculate distance and velocity
        distance_data = get_distance(player_location, objX, objY)
        velocity = calculate_object_velocity(objType, [objX, objY, objType, objScore], motion_history)

        # Assess threat level
        threat_level = assess_threat_level(objType, distance_data[DISTANCE], velocity)

        if DEBUG_LEVEL >= DEBUG_HIGH:
            print(f"Object: {objType} at ({objX:.1f}, {objY:.1f}) "
                  f"dist={distance_data[DISTANCE]:.1f} vel={velocity:.1f} threat={threat_level:.1f}")

        # Track highest threat object
        if threat_level > result['highest_threat']:
            result['highest_threat'] = threat_level
            result['highest_threat_object'] = [objX, objY, objType, objScore, threat_level]

        # Track closest objects in each firing priority category
        if is_projectile(objType):
            if distance_data[DISTANCE] < result['closest_projectile_distance']:
                result['closest_projectile_distance'] = distance_data[DISTANCE]
                result['closest_projectile'] = [objX, objY, objType, objScore, threat_level]
        elif is_chase_enemy(objType):
            if distance_data[DISTANCE] < result['closest_chase_enemy_distance']:
                result['closest_chase_enemy_distance'] = distance_data[DISTANCE]
                result['closest_chase_enemy'] = [objX, objY, objType, objScore, threat_level]
        elif is_priority_enemy(objType):
            if distance_data[DISTANCE] < result['closest_priority_enemy_distance']:
                result['closest_priority_enemy_distance'] = distance_data[DISTANCE]
                result['closest_priority_enemy'] = [objX, objY, objType, objScore, threat_level]
        elif is_enemy(objType):
            if distance_data[DISTANCE] < result['closest_enemy_distance']:
                result['closest_enemy_distance'] = distance_data[DISTANCE]
                result['closest_enemy_distance_data'] = distance_data
                result['closest_enemy'] = [objX, objY, objType, objScore, threat_level]
        elif is_hulk(objType):
            if distance_data[DISTANCE] < result['closest_hulk_distance']:
                result['closest_hulk_distance'] = distance_data[DISTANCE]
                result['closest_hulk_distance_data'] = distance_data
                result['closest_hulk'] = [objX, objY, objType, objScore, threat_level]

        # Categorize objects
        if is_civilian(objType):
            result['civilians'].append([objX, objY, objType, objScore])
        else:
            if threat_level > 2.0:  # Only consider objects with significant threat
                result['dangerous_objects'].append([objX, objY, objType, objScore, threat_level])

            # Create comprehensive obstacles list for pathfinding
            result['all_obstacles'].append([objX, objY, objType, objScore, threat_level])

    return result
