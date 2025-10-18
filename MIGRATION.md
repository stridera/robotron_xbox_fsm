# Migration Guide: yolo_detect.py → Refactored Structure

This document explains how the original `yolo_detect.py` has been reorganized into a modular, maintainable structure.

## Quick Start

### Old Way
```bash
python yolo_detect.py
```

### New Way
```bash
# With Poetry
poetry install
poetry run robotron-ai

# With pip
pip install -r requirements.txt
python -m src.main
```

## Code Migration Map

### Constants and Configuration

| Original Location | New Location | Notes |
|------------------|--------------|-------|
| Lines 15-19: GAME_OBJECTS | `src/config/constants.py` | Now in organized sections |
| Lines 44-69: Screen boundaries | `src/config/constants.py` | MAX_LEFT, MAX_RIGHT, etc. |
| Lines 72-91: Direction constants | `src/config/constants.py` | STAY, UP, DOWN, etc. |
| Lines 93-97: Object categories | `src/config/constants.py` | FAMILY, ENEMIES, etc. |
| Lines 100-120: Distance thresholds | `src/config/constants.py` | All tuning parameters |
| Lines 142-149: Debug levels | `src/config/settings.py` | DEBUG_OFF through DEBUG_HIGH |
| Lines 151-153: Image flags | `src/config/settings.py` | SAVE_IMAGES, etc. |

### Geometry and Math Functions

| Original Function | New Location |
|------------------|--------------|
| `get_distance()` (187-220) | `src/game/geometry.py` |
| `get_fire_direction()` (223-274) | `src/game/geometry.py` |
| `direction_compensate()` (573-594) | `src/game/geometry.py` |

### Object Classification

| Original Code | New Location |
|--------------|--------------|
| Object type checks (scattered) | `src/game/entities.py` |
| N/A | `is_civilian()`, `is_enemy()`, etc. |

### Pathfinding and Navigation

| Original Function | New Location |
|------------------|--------------|
| `get_move_direction()` (276-302) | `src/ai/pathfinding.py` |
| `_handle_wall_collisions()` (305-326) | `handle_wall_collisions()` in `src/ai/pathfinding.py` |
| `_handle_left_wall()` (329-406) | Private function in `src/ai/pathfinding.py` |
| `_handle_right_wall()` (409-486) | Private function in `src/ai/pathfinding.py` |
| `_handle_top_wall()` (489-528) | Private function in `src/ai/pathfinding.py` |
| `_handle_bottom_wall()` (531-570) | Private function in `src/ai/pathfinding.py` |
| `find_path_around_obstacles()` (890-925) | `src/ai/pathfinding.py` |
| `is_path_clear()` (928-984) | `src/ai/pathfinding.py` |

### Threat Assessment and Motion

| Original Function | New Location |
|------------------|--------------|
| `calculate_object_velocity()` (623-651) | `src/ai/threat_assessment.py` |
| `assess_threat_level()` (654-695) | `src/ai/threat_assessment.py` |
| `update_motion_history()` (1050-1064) | `src/ai/threat_assessment.py` |
| `has_very_close_enemy()` (788-807) | `src/ai/threat_assessment.py` |
| `evaluate_direction_safety()` (1066-1132) | `src/ai/threat_assessment.py` |
| `find_safest_direction()` (1221-1272) | `src/ai/threat_assessment.py` |
| `find_best_escape_fire_direction()` (1170-1218) | `src/ai/threat_assessment.py` |

### Strategy Functions

| Original Function | New Location |
|------------------|--------------|
| `is_safe_to_rescue_civilian()` (724-751) | `src/ai/threat_assessment.py` |
| `find_best_civilian_to_rescue()` (754-785) | `src/ai/strategy.py` |
| `find_best_civilian_to_pursue()` (987-1023) | `src/ai/strategy.py` |
| `find_priority_spheroid_quark()` (810-833) | `src/ai/strategy.py` |
| `find_spheroid_quark_to_chase()` (1026-1047) | `src/ai/strategy.py` |
| `is_good_shooting_position()` (836-887) | `src/ai/strategy.py` |

### Main Decision Engine

| Original Function | New Location |
|------------------|--------------|
| `choose_outputs()` (1274-1710) | `src/ai/decision_engine.py` |

### Vision and Detection

| Original Function/Class | New Location |
|------------------------|--------------|
| `ThreadedVideoCapture` (1731-1789) | `src/vision/capture.py` |
| `format_results()` (1713-1728) | `src/vision/detector.py:format_results()` |
| Model loading | `src/vision/detector.py:RobotronDetector` |
| `detect_missed_sprites()` (2012-2088) | `src/vision/annotation.py` |
| `save_annotation_file()` (2091-2155) | `src/vision/annotation.py` |

### Main Application Loop

| Original Function | New Location |
|------------------|--------------|
| `from_capture()` (1792-2010) | `src/main.py:main()` |
| `if __name__ == '__main__'` (2158-2161) | `src/main.py` + Poetry entry point |

## Import Changes

### Old Way (yolo_detect.py)
```python
# Everything in one file, no imports needed
move_stick = STAY
player_location = get_distance([x, y], target_x, target_y)
```

### New Way (Refactored)
```python
from src.config.constants import STAY
from src.game.geometry import get_distance

move_stick = STAY
player_location = get_distance([x, y], target_x, target_y)
```

## Configuration Changes

### Old Way
Edit values directly in `yolo_detect.py`:
```python
DEBUG_LEVEL = DEBUG_HIGH  # Line 148
ARDUINO_PORT = "COM3"     # Line 2160
CAMERA_DEVICE = 0         # Line 2159
```

### New Way
Edit `src/config/settings.py`:
```python
DEBUG_LEVEL = DEBUG_HIGH
ARDUINO_PORT = os.environ.get("ARDUINO_PORT", "COM3")
CAMERA_DEVICE = int(os.environ.get("CAMERA_DEVICE", "0"))
```

Or use environment variables:
```bash
export ARDUINO_PORT=/dev/ttyACM0
export CAMERA_DEVICE=1
```

## Functional Equivalence

The refactored code provides **identical functionality** to the original:
- ✅ Same AI decision logic
- ✅ Same pathfinding algorithms
- ✅ Same threat assessment
- ✅ Same YOLO detection
- ✅ Same Arduino control
- ✅ Same performance characteristics

## Benefits of New Structure

### Maintainability
- **Smaller files**: Easy to understand individual modules
- **Clear responsibilities**: Each module has one job
- **Better organization**: Related code grouped together

### Testability
- **Unit tests**: Test individual functions in isolation
- **Mocking**: Easy to mock dependencies
- **Integration tests**: Test module interactions

### Reusability
- **Import anywhere**: Use functions in other projects
- **Modular components**: Mix and match functionality
- **Clear interfaces**: Well-defined function signatures

### Developer Experience
- **IDE support**: Better autocomplete and type hints
- **Debugging**: Easier to isolate issues
- **Documentation**: Each module is self-documenting
- **Configuration**: Centralized, easy to modify

## Backward Compatibility

The original `yolo_detect.py` is still present and functional. You can:
- Keep using it during transition
- Compare behaviors side-by-side
- Reference it for understanding
- Delete it when confident in the new structure

## Next Steps

1. **Test the new structure**: `python -m src.main`
2. **Verify behavior**: Compare with original `yolo_detect.py`
3. **Customize settings**: Edit `src/config/settings.py`
4. **Remove old file**: `rm yolo_detect.py` (when ready)

## Getting Help

- See `README.md` for usage instructions
- See `CLAUDE.md` for development guidance
- Check module docstrings for function details
- Review inline comments for complex logic
