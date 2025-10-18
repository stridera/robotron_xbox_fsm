"""
Runtime configuration settings for Robotron AI.

This module contains runtime settings that can be modified without changing
the core constants, such as debug levels, ports, and file paths.
"""

import os
from pathlib import Path

# =============================================================================
# DEBUG LEVELS
# =============================================================================

DEBUG_OFF = 0
DEBUG_LOW = 1
DEBUG_MED = 2
DEBUG_HIGH = 3

# Current debug level
DEBUG_LEVEL = DEBUG_HIGH
DEBUG_TIME = 1

# =============================================================================
# IMAGE CAPTURE SETTINGS
# =============================================================================

# -1 to disable, any other value to enable
SAVE_IMAGES = -1
SAVE_ANNOTATED_IMAGES = -1

# =============================================================================
# HARDWARE CONFIGURATION
# =============================================================================

# Arduino serial port
# Windows: "COM3", Linux: "/dev/ttyACM0", Mac: "/dev/tty.usbmodem*"
ARDUINO_PORT = os.environ.get("ARDUINO_PORT", "COM3")

# Camera device index
CAMERA_DEVICE = int(os.environ.get("CAMERA_DEVICE", "0"))

# Camera settings
CAMERA_WIDTH = 1280
CAMERA_HEIGHT = 720
CAMERA_FPS = 60

# =============================================================================
# MODEL CONFIGURATION
# =============================================================================

# Path to YOLO model weights
PROJECT_ROOT = Path(__file__).parent.parent.parent
WEIGHTS_PATH = PROJECT_ROOT / "weights" / "best_11_1500.pt"

# =============================================================================
# AI STRATEGY CONFIGURATION
# =============================================================================

# AI Strategy to use: 'default' or 'expert_fsm_v6'
# - 'default': Original AI from refactored yolo_detect.py
# - 'expert_fsm_v6': Advanced FSM with entity tracking and trajectory prediction
AI_STRATEGY = os.environ.get("AI_STRATEGY", "default")

# =============================================================================
# GLOBAL STATE TRACKING
# =============================================================================

# Game state (can be modified at runtime)
game_state = {
    'level': 1,
    'civilians_saved': 0,
    'enemies_destroyed': 0,
    'last_civilian_position': None,
    'threat_level': 0
}

# Motion history for tracking object movement
motion_history = []

# Last time missed sprite detection ran
last_missed_sprite_detection_time = 0
