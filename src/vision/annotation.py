"""
Annotation and missed sprite detection for Robotron AI.

This module handles detection of sprites that might have been missed by YOLO
and saves annotation files for model improvement.
"""

import cv2
import numpy as np
import json
import os
from typing import List, Dict

from ..config.constants import PLAY_AREA


def detect_missed_sprites(image, detected_objects: List, play_area: List, frame_count: int) -> List:
    """
    Detect sprites that might have been missed by the YOLO model.
    Uses template matching and color-based detection to find potential sprites.

    Args:
        image: The input image (BGR format)
        detected_objects: List of objects already detected by YOLO
        play_area: [x1, y1, x2, y2] coordinates of the play area
        frame_count: Current frame number

    Returns:
        List of missed sprite annotations
    """
    missed_sprites = []

    # Crop to play area
    x1, y1, x2, y2 = play_area
    play_image = image[y1:y2, x1:x2]

    # Convert to different color spaces for better detection
    hsv = cv2.cvtColor(play_image, cv2.COLOR_BGR2HSV)
    gray = cv2.cvtColor(play_image, cv2.COLOR_BGR2GRAY)

    # Define color ranges for different sprite types
    color_ranges = {
        'enemy': {
            'red': ([0, 50, 50], [10, 255, 255]),
            'red2': ([170, 50, 50], [180, 255, 255])
        },
        'bullet': {
            'white': ([0, 0, 200], [180, 30, 255])
        },
        'civilian': {
            'blue': ([100, 50, 50], [130, 255, 255])
        }
    }

    # Check for sprites using color detection
    for sprite_type, colors in color_ranges.items():
        for color_name, (lower, upper) in colors.items():
            # Create mask for this color range
            mask = cv2.inRange(hsv, np.array(lower), np.array(upper))

            # Find contours
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

            for contour in contours:
                # Filter by area (sprites should be within reasonable size range)
                area = cv2.contourArea(contour)
                if 10 < area < 2000:  # Adjust these values based on sprite sizes
                    # Get bounding box
                    x, y, w, h = cv2.boundingRect(contour)

                    # Convert back to full image coordinates
                    full_x = x + x1
                    full_y = y + y1

                    # Check if this sprite overlaps with any detected objects
                    overlaps = False
                    for detected in detected_objects:
                        det_x, det_y, _, _ = detected
                        # Simple overlap check
                        if (abs(full_x - det_x) < 50 and abs(full_y - det_y) < 50):
                            overlaps = True
                            break

                    if not overlaps:
                        # This might be a missed sprite
                        missed_sprites.append({
                            'type': sprite_type,
                            'bbox': [full_x, full_y, full_x + w, full_y + h],
                            'confidence': 0.7,  # Medium confidence for color-based detection
                            'frame': frame_count
                        })

    return missed_sprites


def save_annotation_file(missed_sprites: List[Dict], frame_count: int, red_image):
    """
    Save annotation file in Labelbox format for missed sprites and the corresponding image.

    Args:
        missed_sprites: List of missed sprite annotations
        frame_count: Current frame number
        red_image: The BGR image to save
    """
    if not missed_sprites:
        return

    os.makedirs("annotations", exist_ok=True)

    # Save the image with frame number
    image_filename = f"annotations/frame_{frame_count:06d}.jpg"
    cv2.imwrite(image_filename, red_image)

    # Create Labelbox annotation format
    annotation_data = {
        "dataRow": {
            "globalKey": f"frame_{frame_count:06d}",
            "mediaType": "IMAGE"
        },
        "annotations": []
    }

    for sprite in missed_sprites:
        # Convert bbox to Labelbox format (normalized coordinates)
        x1, y1, x2, y2 = sprite['bbox']
        height, width = red_image.shape[:2]

        # Normalize coordinates
        x1_norm = x1 / width
        y1_norm = y1 / height
        x2_norm = x2 / width
        y2_norm = y2 / height

        annotation = {
            "name": f"missed_{sprite['type']}",
            "value": {
                "bbox": {
                    "left": x1_norm,
                    "top": y1_norm,
                    "width": x2_norm - x1_norm,
                    "height": y2_norm - y1_norm
                }
            },
            "confidence": sprite['confidence']
        }

        annotation_data["annotations"].append(annotation)

    # Save annotation file
    annotation_filename = f"annotations/frame_{frame_count:06d}_missed_sprites.json"

    with open(annotation_filename, 'w') as f:
        json.dump(annotation_data, f, indent=2)

    print(f"Saved annotation file: {annotation_filename} with {len(missed_sprites)} missed sprites")
    print(f"Saved image file: {image_filename}")
