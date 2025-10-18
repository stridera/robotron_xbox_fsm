"""
Game constants and thresholds for Robotron AI.

This module contains all the configuration constants used throughout the application,
including screen boundaries, distance thresholds, and game object definitions.
"""

# =============================================================================
# SPECIAL VALUES
# =============================================================================

INVALID = -1

# =============================================================================
# GAME SCREEN BOUNDARIES (pixels)
# =============================================================================

MAX_LEFT = 319
MAX_RIGHT = 967
MAX_TOP = 595
MAX_BOTTOM = 130
CENTER_X = MAX_LEFT + ((MAX_RIGHT - MAX_LEFT) / 2)  # 643
CENTER_Y = MAX_TOP + ((MAX_BOTTOM - MAX_TOP) / 2)  # 363

IMAGE_SIZE = (720, 1280)  # Expected image size
PLAY_AREA = [116, 309, 608, 974]  # Area to crop for sprite detection

# Adjusted boundaries for movement
BORDER_ADJUST = 20
ADJ_TOP = MAX_TOP - 2
ADJ_BOTTOM = MAX_BOTTOM + 2
ADJ_LEFT = MAX_LEFT + 2
ADJ_RIGHT = MAX_RIGHT - 2

# Y-axis inversion (game coordinate system)
Y_AXIS_INVERSION = MAX_TOP + MAX_BOTTOM  # 723

# =============================================================================
# JOYSTICK DIRECTIONS
# =============================================================================

STAY = 0
UP = 1
UP_RIGHT = 2
RIGHT = 3
DOWN_RIGHT = 4
DOWN = 5
DOWN_LEFT = 6
LEFT = 7
UP_LEFT = 8

# =============================================================================
# MOVE DIRECTIVES
# =============================================================================

TOWARD = 1
AWAY = 0
ADJACENT = 2  # Special case for adjacent movement

# =============================================================================
# GAME OBJECTS
# =============================================================================

# Object types
PLAYER = 'Player'
OBSTACLE = 'Electrode'
HULK = 'Hulk'
BULLET = 'Bullet'

# Object categories
FAMILY = {'Civilian', 'Mommy', 'Daddy', 'Mikey'}
ENEMIES = {'Grunt'}
CHASE_ENEMIES = {'Sphereoid', 'Quark'}
PRIORITY_ENEMIES = {'Enforcer', 'Tank', 'Brain'}
PROJECTILES = {
    'TankShell', 'CruiseMissile', 'Enforcer Bullet',
    'Prog', 'Converted Civilian', 'Brain Bullet'
}

# All game object types detected by YOLO
GAME_OBJECTS = {
    'Player', 'Mommy', 'Daddy', 'Mikey', 'Tank', 'TankShell', 'Grunt',
    'Electrode', 'Hulk', 'Bullet', 'CruiseMissile', 'Brain', 'Enforcer',
    'EnforcerBullet', 'Sphereoid', 'Quark', 'Prog'
}

# =============================================================================
# DISTANCE THRESHOLDS
# =============================================================================

FRAME_MOD = 2
PLAYER_MOVEMENT_CHECK = 5 * FRAME_MOD
ADJACENT_DISTANCE = 115
ADJACENT_HULK_DISTANCE = 50 * 1.8
CLOSE_DISTANCE = 170

# Close range thresholds
CLOSE_FIRE_PRIORITY_ENEMY = 150 * 1.2
CLOSE_MOVE_PRIORITY_ENEMY = 60 * 1.1
CLOSE_FIRE_PROJECTILE = 150 * 1.8
CLOSE_MOVE_PROJECTILE = 100 * 1.1
CLOSE_FIRE_CHASE_ENEMY = 175 * 1.4
CLOSE_MOVE_CHASE_ENEMY = 60 * 1.3
CLOSE_FIRE_ENEMY = 70 * 1.6
CLOSE_MOVE_ENEMY = 65
CLOSE_FIRE_HULK = 60
CLOSE_MOVE_HULK = 80 * 1.1
CLOSE_FIRE_OBSTACLE = 50 * 1.4
CLOSE_MOVE_OBSTACLE = 50
CLOSE_DISTANCE_MOVE_COUNT_LIMIT = 3
CLOSE_MOVE_CIVILIAN = 75

# =============================================================================
# ARRAY INDICES
# =============================================================================

# Object data indices
X_POS = 0
Y_POS = 1
TYPE = 2
SCORE = 3
THREAT_LEVEL = 4

# Distance data indices
DISTANCE = 0
X_DISTANCE = 1
Y_DISTANCE = 2

# Surrounding data indices
SURROUNDING_DISTANCE = 0
SURROUNDING_OBJECT = 1

# =============================================================================
# DETECTION THRESHOLDS
# =============================================================================

MIN_PLAYER_SCORE = 0.5

# =============================================================================
# MOTION DETECTION AND STATE TRACKING
# =============================================================================

MOTION_HISTORY_SIZE = 5  # Number of frames to track for motion detection
MIN_MOTION_THRESHOLD = 3  # Minimum pixels moved to consider motion
THREAT_ESCALATION_FACTOR = 1.5  # Multiplier for threat assessment
SAFE_DISTANCE_MULTIPLIER = 2.0  # Distance multiplier for safety calculations

# =============================================================================
# AGGRESSIVE TARGETING CONSTANTS
# =============================================================================

SPHEROID_QUARK_PRIORITY_DISTANCE = 1000  # Distance to prioritize Spheroids/Quarks
VERY_CLOSE_ENEMY_DISTANCE = 70  # Distance where other enemies take priority
CIVILIAN_AGGRESSIVE_DISTANCE = 250  # Increased distance for civilian rescue
CIVILIAN_SAFETY_DISTANCE = 30  # Minimum safe distance from enemies when rescuing

# =============================================================================
# PATHFINDING AND POSITIONING CONSTANTS
# =============================================================================

CIVILIAN_PURSUIT_DISTANCE = 600  # Maximum distance to pursue civilians
SPHEROID_QUARK_CHASE_DISTANCE = 1000  # Distance to chase Spheroids/Quarks
POSITIONING_TOLERANCE = 20  # Tolerance for diagonal/orthogonal positioning
PATHFINDING_STEP_SIZE = 40  # Step size for pathfinding around obstacles

# =============================================================================
# SPRITE DETECTION
# =============================================================================

MISSED_SPRITE_DETECTION_INTERVAL = 2.0  # seconds between missed sprite checks
