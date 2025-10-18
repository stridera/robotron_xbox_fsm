"""Configuration package for Robotron AI."""

from .constants import *
from .settings import *

__all__ = [
    # Export all constants and settings
    'INVALID', 'MAX_LEFT', 'MAX_RIGHT', 'MAX_TOP', 'MAX_BOTTOM',
    'CENTER_X', 'CENTER_Y', 'PLAY_AREA', 'Y_AXIS_INVERSION',
    'STAY', 'UP', 'DOWN', 'LEFT', 'RIGHT',
    'UP_LEFT', 'UP_RIGHT', 'DOWN_LEFT', 'DOWN_RIGHT',
    'TOWARD', 'AWAY', 'ADJACENT',
    'PLAYER', 'OBSTACLE', 'HULK', 'BULLET',
    'FAMILY', 'ENEMIES', 'CHASE_ENEMIES', 'PRIORITY_ENEMIES', 'PROJECTILES',
    'GAME_OBJECTS',
    'X_POS', 'Y_POS', 'TYPE', 'SCORE', 'THREAT_LEVEL',
    'DISTANCE', 'X_DISTANCE', 'Y_DISTANCE',
    'DEBUG_OFF', 'DEBUG_LOW', 'DEBUG_MED', 'DEBUG_HIGH',
    'DEBUG_LEVEL', 'DEBUG_TIME',
    'ARDUINO_PORT', 'CAMERA_DEVICE',
    'WEIGHTS_PATH', 'game_state', 'motion_history',
]
