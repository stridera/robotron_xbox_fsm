# Robotron AI Controller

An AI-powered controller for the Robotron arcade game using YOLO object detection and intelligent decision-making algorithms.

## Overview

This project uses computer vision and AI to autonomously play Robotron:
- **YOLO Object Detection**: Custom-trained model to detect game sprites (enemies, civilians, projectiles, player)
- **Intelligent Decision Engine**: Priority-based AI that evaluates threats, rescues civilians, and navigates obstacles
- **Real-time Control**: Arduino-based controller interface for game input
- **Motion Tracking**: Analyzes object velocity for better threat assessment
- **Pathfinding**: Smart navigation around obstacles and walls

## Features

- **Advanced Threat Assessment**: Evaluates enemies by type, distance, and velocity
- **Aggressive Targeting**: Prioritizes Spheroids and Quarks (enemies that spawn other enemies)
- **Civilian Rescue**: Safely navigates to rescue civilians while avoiding threats
- **Smart Collision Avoidance**: Evaluates all 8 directions for safest movement
- **Wall Detection**: Handles screen boundaries with intelligent direction adjustment
- **Motion History**: Tracks object movement across frames for velocity calculations

## Installation

### Using Poetry (Recommended)

```bash
# Install Poetry if you don't have it
curl -sSL https://install.python-poetry.org | python3 -

# Install dependencies
poetry install

# Run the application
poetry run robotron-ai
```

### Using pip (Fallback)

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the application
python -m src.main
```

## Configuration

### Environment Variables

```bash
# Arduino serial port (default: COM3 on Windows, /dev/ttyACM0 on Linux)
export ARDUINO_PORT="/dev/ttyACM0"

# Camera device index (default: 0)
export CAMERA_DEVICE=0

# AI Strategy (default: 'default', options: 'default', 'expert_fsm_v6')
export AI_STRATEGY="expert_fsm_v6"
```

### AI Strategies

The system supports multiple AI strategies:

**`default`** - Original AI from refactored yolo_detect.py
- Priority-based decision making
- Threat assessment with motion tracking
- Pathfinding and collision avoidance
- Civilian rescue logic

**`expert_fsm_v6`** - Advanced FSM with entity tracking
- Goal-oriented planning (commits to targets, not actions)
- Trajectory prediction for bullets
- Perpendicular bullet dodging
- Lead shots for moving enemies
- Escape corridor planning
- Proactive threat avoidance

Select a strategy by setting the `AI_STRATEGY` environment variable or editing `src/config/settings.py`

### Settings File

Edit `src/config/settings.py` to configure:
- **Debug levels**: `DEBUG_OFF`, `DEBUG_LOW`, `DEBUG_MED`, `DEBUG_HIGH`
- **Image saving**: Enable/disable frame capture
- **Camera settings**: Resolution, FPS
- **Model path**: YOLO weights location

### Constants File

Edit `src/config/constants.py` to tune:
- **Distance thresholds**: How close objects must be for actions
- **Threat levels**: Base threat values for different enemy types
- **Pathfinding parameters**: Step size, tolerance
- **Game boundaries**: Screen coordinates

## Project Structure

```
robotron_xbox_fsm/
├── src/
│   ├── config/              # Configuration and constants
│   │   ├── constants.py     # Game constants, thresholds, object types
│   │   └── settings.py      # Runtime settings, debug levels
│   ├── control/             # Arduino controller interface
│   │   ├── controller.py    # Joystick input handling
│   │   └── output.py        # Serial communication with Arduino
│   ├── game/                # Game logic and geometry
│   │   ├── entities.py      # Object categorization (enemies, civilians, etc.)
│   │   └── geometry.py      # Distance calculations, direction finding
│   ├── ai/                  # AI decision making
│   │   ├── decision_engine.py  # Main choose_outputs() function
│   │   ├── pathfinding.py      # Obstacle avoidance, wall collision
│   │   ├── threat_assessment.py # Threat evaluation, motion tracking
│   │   └── strategy.py         # High-level strategies (rescue, targeting)
│   ├── vision/              # Computer vision
│   │   ├── capture.py       # Optimized video capture
│   │   ├── detector.py      # YOLO model integration
│   │   └── annotation.py    # Missed sprite detection
│   └── main.py              # Application entry point
├── weights/                 # YOLO model weights
├── pyproject.toml           # Poetry configuration
├── requirements.txt         # Pip requirements (fallback)
├── README.md               # This file
└── CLAUDE.md               # AI assistant guidance
```

## How It Works

### 1. Video Capture
`ThreadedVideoCapture` captures frames from the game screen with minimal latency using buffer optimization.

### 2. Object Detection
Custom-trained YOLO model detects:
- Player position
- Enemy types (Grunts, Spheroids, Quarks, Tanks, Brains, Enforcers, Hulks)
- Civilians (Mommy, Daddy, Mikey)
- Projectiles (Tank shells, missiles, enemy bullets)
- Obstacles (Electrodes)

### 3. AI Decision Making

The `choose_outputs()` function implements a priority-based decision system:

1. **Immediate Threat Response** - Fire at very high threats
2. **Aggressive Spheroid/Quark Targeting** - Prioritize enemies that spawn others
3. **Positioning** - Move to better shooting positions
4. **Collision Avoidance** - Escape from surrounded situations
5. **Targeted Firing** - Fire at nearest threats in priority order
6. **Civilian Rescue** - Navigate safely to save civilians
7. **Offensive Action** - Engage remaining enemies
8. **Exploration** - Move toward center when no clear objective

### 4. Controller Output
Arduino controller translates AI decisions into 8-directional joystick movements and button presses.

## Development

### Running Tests
```bash
poetry run pytest
```

### Code Formatting
```bash
poetry run black src/
```

### Type Checking
```bash
poetry run mypy src/
```

## Hardware Requirements

- **Camera**: USB webcam pointed at game screen (1280x720 @ 60fps recommended)
- **Arduino Controller**: Compatible with serial communication
  - Use the included Arduino sketch (if provided)
  - Default baud rate: 9600
- **Computer**: Capable of running YOLO inference in real-time
  - GPU recommended for best performance
  - CPU inference works but may have lower FPS

## Model Training

The YOLO model (`weights/best_11_1500.pt`) is custom-trained on Robotron game sprites. To retrain:

1. Collect training images from gameplay
2. Annotate sprites using the missed sprite detection system
3. Train using Ultralytics YOLO:
   ```bash
   yolo train data=robotron.yaml model=yolo11n.pt epochs=100
   ```

## Troubleshooting

### Camera Not Found
- Check `CAMERA_DEVICE` setting
- Try different device indices (0, 1, 2, etc.)
- Verify camera permissions

### Arduino Not Connecting
- Check serial port configuration
- Verify Arduino is connected and recognized
- Try different COM ports (Windows) or /dev/tty* (Linux)

### Low FPS
- Reduce `CAMERA_FPS` setting
- Lower camera resolution
- Increase `FRAME_MOD` to process fewer frames
- Ensure GPU is being used for YOLO inference

### Player Not Detected
- Adjust `MIN_PLAYER_SCORE` threshold
- Retrain model with more player sprite examples
- Check lighting and camera angle

## Contributing

Contributions welcome! Areas for improvement:
- Additional enemy behavior patterns
- Better pathfinding algorithms
- Model accuracy improvements
- Performance optimizations

## License

[Your License Here]

## Acknowledgments

- Built with [Ultralytics YOLO](https://github.com/ultralytics/ultralytics)
- Inspired by classic Robotron gameplay
