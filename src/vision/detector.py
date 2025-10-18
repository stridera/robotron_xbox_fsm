"""
YOLO detection module for Robotron AI.

This module handles YOLO model loading and object detection.
"""

from typing import List
from ultralytics import YOLO
import warnings
import sys

from ..config.settings import WEIGHTS_PATH

# Fix pathlib for Windows compatibility (only on Windows)
if sys.platform == "win32":
    import pathlib
    temp = pathlib.PosixPath
    pathlib.PosixPath = pathlib.WindowsPath

warnings.simplefilter(action='ignore', category=FutureWarning)


class RobotronDetector:
    """YOLO-based object detector for Robotron game objects."""

    def __init__(self, weights_path: str = None):
        """
        Initialize the YOLO detector.

        Args:
            weights_path: Path to YOLO model weights. If None, uses default from settings.
        """
        if weights_path is None:
            weights_path = str(WEIGHTS_PATH)

        self.model = YOLO(weights_path)

    def predict(self, image) -> List:
        """
        Run YOLO detection on an image.

        Args:
            image: PIL Image or numpy array

        Returns:
            YOLO results object
        """
        return self.model.predict(image)

    def format_results(self, results) -> List:
        """
        Format YOLO results into simplified format.

        Args:
            results: YOLO results from predict()

        Returns:
            List of [x_center, y_center, class_name, confidence] for each detection
        """
        data = []
        for result in results:
            for box in result.boxes:
                class_id = result.names[int(box.cls)]
                confidence = box.conf.item()
                xmin, ymin, xmax, ymax = box.xyxy[0].tolist()
                x_center = (xmin + xmax) / 2
                y_center = (ymin + ymax) / 2
                data.append([x_center, y_center, class_id, confidence])
        return data
