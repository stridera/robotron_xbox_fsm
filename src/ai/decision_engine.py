"""
Main decision engine for Robotron AI.

This module contains the core choose_outputs function that evaluates
all game objects and determines optimal movement and firing decisions.
"""

from typing import List, Tuple
from ..config.constants import (
    X_POS, Y_POS, TYPE, SCORE, THREAT_LEVEL,
    DISTANCE, SURROUNDING_DISTANCE, SURROUNDING_OBJECT,
    INVALID, STAY, TOWARD, AWAY,
    Y_AXIS_INVERSION, MIN_PLAYER_SCORE, CENTER_X, CENTER_Y,
    ADJACENT_DISTANCE, CLOSE_FIRE_PRIORITY_ENEMY,
    CLOSE_MOVE_ENEMY, CLOSE_MOVE_HULK
)
from ..config.settings import game_state, DEBUG_LEVEL, DEBUG_LOW, DEBUG_HIGH
from ..game.geometry import get_distance, get_fire_direction
from ..game.entities import is_player, is_bullet, is_hulk
from ..ai.threat_assessment import (
    update_motion_history, has_very_close_enemy,
    find_safest_direction, find_best_escape_fire_direction
)
from ..ai.strategy import (
    find_priority_spheroid_quark, find_spheroid_quark_to_chase,
    is_good_shooting_position, find_best_civilian_to_pursue,
    categorize_objects
)
from ..ai.pathfinding import find_path_around_obstacles, handle_wall_collisions


def choose_outputs(
    object_list: List,
    prior_player_x: float,
    prior_player_y: float
) -> Tuple[int, int, float, float, bool]:
    """
    Evaluate all objects on screen and determine the best joystick outputs.

    This is the main decision-making function that implements the AI's behavior
    priority system:
    1. Immediate threat response
    2. Aggressive Spheroid/Quark targeting
    3. Spheroid/Quark chasing for positioning
    4. Collision avoidance
    5. Targeted firing (priority order)
    6. Civilian pursuit
    7. Offensive action
    8. Exploration

    Args:
        object_list: List of detected objects [x, y, type, confidence]
        prior_player_x: Previous player X position
        prior_player_y: Previous player Y position

    Returns:
        Tuple of (move_stick, fire_stick, player_x, player_y, player_found)
    """
    # Update motion history for this frame
    update_motion_history(object_list)

    move_stick = INVALID
    fire_stick = INVALID
    player_location = INVALID
    player_found = INVALID

    # Initialize surroundings array (element 0 unused, directions 1-8)
    surroundings = [INVALID for _ in range(9)]

    # =============================================================================
    # STEP 1: FIND PLAYER
    # =============================================================================
    for obj in object_list:
        objX, objY, objType, objScore = obj
        # Y Axis inversion for game coordinate system
        objY = Y_AXIS_INVERSION - objY

        if is_player(objType) and objScore > MIN_PLAYER_SCORE:
            if player_found == INVALID:
                player_found = True
                player_location = [objX, objY]
                if DEBUG_LEVEL >= DEBUG_LOW:
                    print(f"Player found at x {objX} y {objY} score {objScore}")
            else:
                # Multiple players detected, choose closest to previous position
                current_distance = get_distance([objX, objY], prior_player_x, prior_player_y)
                existing_distance = get_distance(player_location, prior_player_x, prior_player_y)

                if current_distance[DISTANCE] < existing_distance[DISTANCE]:
                    player_location = [objX, objY]
                    if DEBUG_LEVEL >= DEBUG_LOW:
                        print(f"Switched to closer player at x {objX} y {objY}")

    if player_found == INVALID:
        if DEBUG_LEVEL >= DEBUG_LOW:
            print(f"NO PLAYER - using previous position: {prior_player_x}, {prior_player_y}")
        player_location = [prior_player_x, prior_player_y]

    # =============================================================================
    # STEP 2: ANALYZE AND CATEGORIZE ALL OBJECTS
    # =============================================================================
    processed_objects = []
    for obj in object_list:
        objX, objY, objType, objScore = obj
        objY = Y_AXIS_INVERSION - objY

        # Skip player and player bullets
        if is_player(objType) or is_bullet(objType):
            continue

        processed_objects.append([objX, objY, objType, objScore])

        # Update surroundings for movement planning
        distance_data = get_distance(player_location, objX, objY)
        object_direction = get_fire_direction(distance_data)
        if (surroundings[object_direction] == INVALID or
            surroundings[object_direction][SURROUNDING_DISTANCE] == INVALID or
            surroundings[object_direction][SURROUNDING_DISTANCE] > distance_data[DISTANCE]):
            surroundings[object_direction] = [distance_data[DISTANCE], [objX, objY, objType, objScore]]

    # Categorize objects and get tracking data
    categorized = categorize_objects(processed_objects, player_location)

    civilians = categorized['civilians']
    dangerous_objects = categorized['dangerous_objects']
    all_obstacles = categorized['all_obstacles']
    highest_threat = categorized['highest_threat']
    highest_threat_object = categorized['highest_threat_object']
    closest_projectile = categorized['closest_projectile']
    closest_chase_enemy = categorized['closest_chase_enemy']
    closest_priority_enemy = categorized['closest_priority_enemy']
    closest_enemy = categorized['closest_enemy']
    closest_enemy_distance = categorized['closest_enemy_distance']
    closest_enemy_distance_data = categorized['closest_enemy_distance_data']
    closest_hulk = categorized['closest_hulk']
    closest_hulk_distance = categorized['closest_hulk_distance']
    closest_hulk_distance_data = categorized['closest_hulk_distance_data']
    closest_projectile_distance = categorized['closest_projectile_distance']
    closest_chase_enemy_distance = categorized['closest_chase_enemy_distance']
    closest_priority_enemy_distance = categorized['closest_priority_enemy_distance']

    if DEBUG_LEVEL >= DEBUG_HIGH:
        threat_type = highest_threat_object[TYPE] if highest_threat_object != INVALID else "None"
        print(f"Analysis complete - Highest threat: {highest_threat:.1f}, {threat_type}, "
              f"Civilians: {len(civilians)}, Dangerous objects: {len(dangerous_objects)}, "
              f"All obstacles: {len(all_obstacles)}")
        print(f"surroundings: {surroundings}")

    # =============================================================================
    # STEP 3: DECISION MAKING LOGIC
    # =============================================================================
    has_very_close_enemy_check = has_very_close_enemy(player_location, dangerous_objects)
    if DEBUG_LEVEL >= DEBUG_HIGH:
        print(f"has_very_close_enemy_check: {has_very_close_enemy_check}")

    # 1. IMMEDIATE THREAT RESPONSE
    if highest_threat > 6.0 and highest_threat_object != INVALID:
        fire_stick = get_fire_direction(get_distance(player_location,
                                                   highest_threat_object[X_POS],
                                                   highest_threat_object[Y_POS]))
        if DEBUG_LEVEL >= DEBUG_LOW:
            print(f"Firing at immediate threat: {highest_threat_object[TYPE]} "
                  f"(threat level: {highest_threat:.1f})")

    # 2. AGGRESSIVE SPHEROID/QUARK TARGETING
    if fire_stick == INVALID and not has_very_close_enemy_check:
        priority_spheroid_quark = find_priority_spheroid_quark(dangerous_objects, player_location)

        if priority_spheroid_quark != INVALID:
            obj_distance = get_distance(player_location,
                                      priority_spheroid_quark[X_POS],
                                      priority_spheroid_quark[Y_POS])

            # Check if we're in a good shooting position
            if is_good_shooting_position(player_location, priority_spheroid_quark, surroundings):
                fire_stick = get_fire_direction(obj_distance)
                if DEBUG_LEVEL >= DEBUG_LOW:
                    print(f"AGGRESSIVE TARGETING: Firing at {priority_spheroid_quark[TYPE]} "
                          f"at distance {obj_distance[DISTANCE]:.1f}")
            else:
                # Move to get into better shooting position using pathfinding
                if move_stick == INVALID:
                    path_direction = find_path_around_obstacles(
                        player_location, priority_spheroid_quark, all_obstacles
                    )

                    if path_direction != INVALID:
                        move_stick = handle_wall_collisions(
                            path_direction, player_location, all_obstacles
                        )
                        if DEBUG_LEVEL >= DEBUG_LOW:
                            print(f"POSITIONING: Moving toward {priority_spheroid_quark[TYPE]} "
                                  f"for better shot at distance {obj_distance[DISTANCE]:.1f}")
                    else:
                        # Fallback to direct movement
                        from ..ai.pathfinding import get_move_direction
                        move_stick = get_move_direction(obj_distance, TOWARD, player_location)
                        if DEBUG_LEVEL >= DEBUG_LOW:
                            print(f"POSITIONING FALLBACK: Direct movement toward "
                                  f"{priority_spheroid_quark[TYPE]}")

    # 3. SPHEROID/QUARK CHASING
    if move_stick == INVALID and not has_very_close_enemy_check:
        spheroid_quark_to_chase = find_spheroid_quark_to_chase(
            dangerous_objects, player_location, surroundings
        )

        if spheroid_quark_to_chase != INVALID:
            obj_distance = get_distance(player_location,
                                      spheroid_quark_to_chase[X_POS],
                                      spheroid_quark_to_chase[Y_POS])

            # Use pathfinding to avoid obstacles when chasing
            path_direction = find_path_around_obstacles(
                player_location, spheroid_quark_to_chase, all_obstacles
            )

            if path_direction != INVALID:
                move_stick = handle_wall_collisions(path_direction, player_location, all_obstacles)
                if DEBUG_LEVEL >= DEBUG_LOW:
                    print(f"CHASING: Moving toward {spheroid_quark_to_chase[TYPE]} "
                          f"for better positioning at distance {obj_distance[DISTANCE]:.1f}")
            else:
                # Fallback to direct movement
                from ..ai.pathfinding import get_move_direction
                move_stick = get_move_direction(obj_distance, TOWARD, player_location)

    # 4. COLLISION AVOIDANCE
    if highest_threat > 4.0 and highest_threat_object != INVALID:
        threat_distance = get_distance(player_location,
                                     highest_threat_object[X_POS],
                                     highest_threat_object[Y_POS])

        # If threat is very close or very high, use smart collision avoidance
        if threat_distance[DISTANCE] < ADJACENT_DISTANCE or highest_threat > 7.0:
            safest_direction = find_safest_direction(
                player_location, surroundings, all_obstacles, civilians
            )

            if safest_direction != INVALID:
                move_stick = handle_wall_collisions(safest_direction, player_location, all_obstacles)
                if DEBUG_LEVEL >= DEBUG_LOW:
                    print(f"Smart collision avoidance: moving in direction {safest_direction} "
                          f"away from threat {highest_threat_object[TYPE]}")
            else:
                # Player is surrounded - don't move, fire instead
                move_stick = STAY
                fire_stick = find_best_escape_fire_direction(player_location, dangerous_objects)
                if DEBUG_LEVEL >= DEBUG_LOW:
                    print(f"Surrounded by adjacent threats - firing in direction {fire_stick}")

    # 4.5. TARGETED FIRING
    if fire_stick == INVALID:
        # Fire on nearest projectile
        if closest_projectile != INVALID:
            fire_stick = get_fire_direction(get_distance(player_location,
                                                       closest_projectile[X_POS],
                                                       closest_projectile[Y_POS]))
            if DEBUG_LEVEL >= DEBUG_LOW:
                print(f"Firing at nearest PROJECTILE: {closest_projectile[TYPE]} "
                      f"at distance {closest_projectile_distance:.1f}")

        # Fire on nearest chase enemy
        elif closest_chase_enemy != INVALID:
            fire_stick = get_fire_direction(get_distance(player_location,
                                                       closest_chase_enemy[X_POS],
                                                       closest_chase_enemy[Y_POS]))
            if DEBUG_LEVEL >= DEBUG_LOW:
                print(f"Firing at nearest CHASE_ENEMY: {closest_chase_enemy[TYPE]} "
                      f"at distance {closest_chase_enemy_distance:.1f}")

        # Fire on nearest priority enemy
        elif closest_priority_enemy != INVALID:
            fire_stick = get_fire_direction(get_distance(player_location,
                                                       closest_priority_enemy[X_POS],
                                                       closest_priority_enemy[Y_POS]))
            if DEBUG_LEVEL >= DEBUG_LOW:
                print(f"Firing at nearest PRIORITY_ENEMY: {closest_priority_enemy[TYPE]} "
                      f"at distance {closest_priority_enemy_distance:.1f}")

    # 5. CIVILIAN PURSUIT
    if move_stick == INVALID and civilians:
        best_civilian = find_best_civilian_to_pursue(civilians, player_location, all_obstacles)

        if best_civilian != INVALID:
            civilian_distance = get_distance(player_location,
                                           best_civilian[X_POS],
                                           best_civilian[Y_POS])

            # Use smart direction evaluation for safer civilian pursuit
            safest_direction = find_safest_direction(
                player_location, surroundings, all_obstacles, civilians
            )

            if safest_direction != INVALID:
                # Check if safest direction is roughly toward the civilian
                civilian_direction = get_fire_direction(civilian_distance)
                if (safest_direction == civilian_direction or
                    abs(safest_direction - civilian_direction) <= 1):
                    move_stick = handle_wall_collisions(
                        safest_direction, player_location, all_obstacles
                    )
                    if DEBUG_LEVEL >= DEBUG_LOW:
                        print(f"PURSUIT: Moving toward civilian {best_civilian[TYPE]} "
                              f"at distance {civilian_distance[DISTANCE]:.1f}")
                else:
                    # Use pathfinding if safest direction doesn't align
                    path_direction = find_path_around_obstacles(
                        player_location, best_civilian, all_obstacles
                    )
                    if path_direction != INVALID:
                        move_stick = handle_wall_collisions(
                            path_direction, player_location, all_obstacles
                        )
            else:
                # Fallback to direct approach
                from ..ai.pathfinding import get_move_direction
                move_stick = get_move_direction(civilian_distance, TOWARD, player_location)

    # 6. OFFENSIVE ACTION
    if fire_stick == INVALID and dangerous_objects:
        # Sort by threat level and distance
        dangerous_objects.sort(
            key=lambda x: (-x[THREAT_LEVEL], get_distance(player_location, x[X_POS], x[Y_POS])[DISTANCE])
        )

        for dangerous_obj in dangerous_objects[:3]:  # Check top 3 threats
            # Skip Hulks
            if is_hulk(dangerous_obj[TYPE]):
                continue

            obj_distance = get_distance(player_location, dangerous_obj[X_POS], dangerous_obj[Y_POS])

            # Fire at closest high-threat target
            if obj_distance[DISTANCE] < CLOSE_FIRE_PRIORITY_ENEMY:
                fire_stick = get_fire_direction(obj_distance)
                if DEBUG_LEVEL >= DEBUG_LOW:
                    print(f"Firing at {dangerous_obj[TYPE]} (threat: {dangerous_obj[THREAT_LEVEL]:.1f})")
                break

    # 7. EXPLORATION
    if move_stick == INVALID:
        # Move away from close enemies or hulks
        if closest_enemy != INVALID and closest_enemy_distance <= CLOSE_MOVE_ENEMY:
            from ..ai.pathfinding import get_move_direction
            move_stick = get_move_direction(closest_enemy_distance_data, AWAY, player_location)
            if DEBUG_LEVEL >= DEBUG_LOW:
                print(f"EXPLORATION: Moving away from close enemy {closest_enemy[TYPE]}")
        elif closest_hulk != INVALID and closest_hulk_distance <= CLOSE_MOVE_HULK:
            from ..ai.pathfinding import get_move_direction
            move_stick = get_move_direction(closest_hulk_distance_data, AWAY, player_location)
            if DEBUG_LEVEL >= DEBUG_LOW:
                print(f"EXPLORATION: Moving away from close hulk")
        else:
            center_distance = get_distance(player_location, CENTER_X, CENTER_Y)

            # Move toward center if far and no immediate threats
            if center_distance[DISTANCE] > 100 and highest_threat < 3.0:
                from ..ai.pathfinding import get_move_direction
                move_stick = get_move_direction(center_distance, TOWARD, player_location)
                if DEBUG_LEVEL >= DEBUG_LOW:
                    print("Moving toward center for exploration")
            else:
                move_stick = STAY
                if DEBUG_LEVEL >= DEBUG_LOW:
                    print("No clear objective - staying in place")

    # 8. DEFAULT FIRE
    if fire_stick == INVALID:
        fire_stick = STAY

    # Update game state
    game_state['threat_level'] = highest_threat

    # Final decision logging
    if DEBUG_LEVEL >= DEBUG_LOW:
        print(f"Final decision - Move: {move_stick}, Fire: {fire_stick}")

    return (move_stick, fire_stick, player_location[X_POS], player_location[Y_POS], player_found)
