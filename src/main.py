"""
Main application entry point for Robotron AI Controller.

This module contains the main game loop that integrates all components:
- Video capture
- YOLO object detection
- AI decision making
- Arduino controller output
"""

import time
import cv2
from PIL import Image

from .config.constants import (
    Y_AXIS_INVERSION, STAY, FRAME_MOD, MOTION_HISTORY_SIZE,
    CENTER_X, CENTER_Y, INVALID, PLAY_AREA, MISSED_SPRITE_DETECTION_INTERVAL
)
from .config.settings import (
    DEBUG_LEVEL, DEBUG_LOW, DEBUG_HIGH, DEBUG_TIME,
    SAVE_IMAGES, SAVE_ANNOTATED_IMAGES,
    ARDUINO_PORT, CAMERA_DEVICE, AI_STRATEGY,
    motion_history, last_missed_sprite_detection_time
)
from .vision import ThreadedVideoCapture, RobotronDetector, detect_missed_sprites, save_annotation_file
from .ai.strategies import get_strategy
from .control import Output


def main(arduino_port: str = None, camera_device: int = None, ai_strategy: str = None):
    """
    Main function to run the Robotron AI controller.

    Args:
        arduino_port: Serial port for Arduino communication (default from settings)
        camera_device: Camera device index (default from settings)
        ai_strategy: AI strategy to use ('default' or 'expert_fsm_v6', default from settings)
    """
    # Use defaults from settings if not provided
    if arduino_port is None:
        arduino_port = ARDUINO_PORT
    if camera_device is None:
        camera_device = CAMERA_DEVICE
    if ai_strategy is None:
        ai_strategy = AI_STRATEGY

    if DEBUG_LEVEL >= DEBUG_HIGH:
        print("Starting Robotron AI Controller")
        print(f"AI Strategy: {ai_strategy}")
        print(f"Arduino port: {arduino_port}")
        print(f"Camera device: {camera_device}")

    # Initialize AI strategy
    start_time = time.time()
    strategy = get_strategy(ai_strategy)
    end_time = time.time()
    if DEBUG_TIME != INVALID:
        print(f"AI strategy '{ai_strategy}' initialization took {(end_time - start_time) * 1000:.2f} ms")

    # Initialize video capture
    start_time = time.time()
    cap = ThreadedVideoCapture(camera_device)
    end_time = time.time()
    if DEBUG_TIME != INVALID:
        print(f"ThreadedVideoCapture initialization took {(end_time - start_time) * 1000:.2f} ms")

    # Validate buffer optimization
    if DEBUG_LEVEL >= DEBUG_LOW:
        if cap.is_buffer_optimized():
            print("✓ Buffer optimization successful - minimal frame buffering enabled")
        else:
            print("⚠ Buffer optimization may not be fully effective")

    # Initialize Arduino controller
    start_time = time.time()
    output = Output(arduino_port)
    end_time = time.time()
    if DEBUG_TIME != INVALID:
        print(f"Output initialization took {(end_time - start_time) * 1000:.2f} ms")

    # Load YOLO model
    start_time = time.time()
    detector = RobotronDetector()
    end_time = time.time()
    if DEBUG_TIME != INVALID:
        print(f"Model loading took {(end_time - start_time) * 1000:.2f} ms")

    # Game state variables
    start_game = INVALID
    frame_count = 0
    empty_frame_count = 0
    global last_missed_sprite_detection_time

    print("\nStarting main game loop...\n")
    image_start_time = time.time()

    try:
        while True:
            status, image = cap.read()
            if not status:
                print("Failed to read frame from camera")
                break

            if image is None:
                print("No image received")
                continue

            if DEBUG_LEVEL >= DEBUG_LOW:
                print(f"FRAME START {frame_count}")

            # Display image
            start_time = time.time()
            cv2.imshow('Robotron AI', image)
            end_time = time.time()
            if DEBUG_TIME != INVALID:
                print(f"cv2.imshow took {(end_time - start_time) * 1000:.2f} ms")

            start_time = time.time()
            cv2.waitKey(1)
            end_time = time.time()
            if DEBUG_TIME != INVALID:
                print(f"cv2.waitKey took {(end_time - start_time) * 1000:.2f} ms")

            # Convert to RGB
            start_time = time.time()
            red_image = image  # Keep BGR for saving
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            end_time = time.time()
            if DEBUG_TIME != INVALID:
                print(f"cv2.cvtColor took {(end_time - start_time) * 1000:.2f} ms")

            # Start game on first frame
            if start_game == INVALID:
                time.sleep(0.1)  # Brief delay for screen to load
                start_time = time.time()
                output.none()
                output.start()
                start_game = True
                end_time = time.time()
                if DEBUG_TIME != INVALID:
                    print(f"output.start took {(end_time - start_time) * 1000:.2f} ms")

            # Convert to PIL image
            start_time = time.time()
            img = Image.fromarray(image)
            end_time = time.time()
            if DEBUG_TIME != INVALID:
                print(f"Image.fromarray took {(end_time - start_time) * 1000:.2f} ms")

            # Process every FRAME_MOD frames
            if frame_count % FRAME_MOD == 0:
                # Run YOLO inference
                start_time = time.time()
                results = detector.predict(img)
                end_time = time.time()
                if DEBUG_TIME != INVALID:
                    print(f"YOLO inference took {(end_time - start_time) * 1000:.2f} ms")

                # Generate annotated frame if needed
                if SAVE_ANNOTATED_IMAGES != INVALID:
                    start_time = time.time()
                    annotated_frame = results[0].plot()
                    end_time = time.time()
                    if DEBUG_TIME != INVALID:
                        print(f"Annotating image took {(end_time - start_time) * 1000:.2f} ms")

                # Format detection results
                start_time = time.time()
                data = detector.format_results(results)
                end_time = time.time()
                if DEBUG_TIME != INVALID:
                    print(f"Formatting results took {(end_time - start_time) * 1000:.2f} ms")

                if DEBUG_LEVEL >= DEBUG_LOW:
                    print(f"Objects detected: {len(data)}")

                if DEBUG_LEVEL >= DEBUG_HIGH:
                    print(f"Objects: {data}")

                # Check for missed sprites (limited to once every 2 seconds)
                current_time = time.time()
                if current_time - last_missed_sprite_detection_time >= MISSED_SPRITE_DETECTION_INTERVAL:
                    start_time = time.time()
                    missed_sprites = detect_missed_sprites(red_image, data, PLAY_AREA, frame_count)
                    if missed_sprites:
                        save_annotation_file(missed_sprites, frame_count, red_image)
                    last_missed_sprite_detection_time = current_time
                    end_time = time.time()
                    if DEBUG_TIME != INVALID:
                        print(f"Missed sprite detection took {(end_time - start_time) * 1000:.2f} ms")
                elif DEBUG_LEVEL >= DEBUG_LOW:
                    time_since_last = current_time - last_missed_sprite_detection_time
                    print(f"Skipping missed sprite detection "
                          f"(last run {time_since_last:.1f}s ago)")

                # Handle empty frames
                if len(data) == 0:
                    empty_frame_count += 1
                    if empty_frame_count == MOTION_HISTORY_SIZE:
                        motion_history.clear()
                        strategy.reset()  # Reset strategy state
                        print(f"No objects detected for {MOTION_HISTORY_SIZE} frames, "
                              f"resetting strategy state")
                    if empty_frame_count > MOTION_HISTORY_SIZE:
                        print(f"No objects detected for {empty_frame_count} frames")
                else:
                    empty_frame_count = 0

                # Get AI decision using selected strategy
                start_time = time.time()
                move, shoot = strategy.decide(data)
                end_time = time.time()
                if DEBUG_TIME != INVALID:
                    print(f"AI decision took {(end_time - start_time) * 1000:.2f} ms")

                if DEBUG_LEVEL >= DEBUG_LOW:
                    print(f"Decision: move={move}, shoot={shoot}")

                # Send control output
                start_time = time.time()
                output.move_and_shoot(move, shoot)
                end_time = time.time()
                if DEBUG_TIME != INVALID:
                    print(f"Output control took {(end_time - start_time) * 1000:.2f} ms")

            # Save images if enabled
            if SAVE_IMAGES != INVALID or SAVE_ANNOTATED_IMAGES != INVALID:
                start_time = time.time()
                if SAVE_IMAGES != INVALID:
                    img_name = f'./images/image_{frame_count}.jpg'
                    cv2.imwrite(img_name, red_image)

                if SAVE_ANNOTATED_IMAGES != INVALID and frame_count % FRAME_MOD == 0:
                    img_name = f'./images/image_an_{frame_count}.jpg'
                    cv2.imwrite(img_name, annotated_frame)

                end_time = time.time()
                if DEBUG_TIME != INVALID:
                    print(f"Saving images took {(end_time - start_time) * 1000:.2f} ms")

            if DEBUG_LEVEL >= DEBUG_LOW:
                print(f"FRAME END {frame_count}")

            frame_count += 1

            # Calculate and display FPS
            image_end_time = time.time()
            image_loop_time = image_end_time - image_start_time
            fps = 1.0 / image_loop_time
            print(f"FPS: {fps:.2f} | Frame time: {image_loop_time * 1000:.2f} ms\n")

            image_start_time = time.time()

    except KeyboardInterrupt:
        print("\n\nShutting down gracefully...")
    finally:
        cap.release()
        output.close()
        cv2.destroyAllWindows()
        print("Robotron AI Controller stopped")


if __name__ == '__main__':
    main()
