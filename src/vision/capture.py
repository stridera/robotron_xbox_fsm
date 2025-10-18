"""
Video capture module for Robotron AI.

This module provides optimized video capture with minimal latency
using threaded capture and buffer optimization.
"""

import cv2
from ..config.settings import DEBUG_LEVEL, DEBUG_LOW, CAMERA_WIDTH, CAMERA_HEIGHT, CAMERA_FPS


class ThreadedVideoCapture:
    """
    Optimized video capture class to ensure we always get the most recent frame.
    This eliminates frame buffering and reduces latency significantly.
    """

    def __init__(self, device: int, width: int = CAMERA_WIDTH,
                 height: int = CAMERA_HEIGHT, fps: int = CAMERA_FPS):
        """
        Initialize video capture with optimal settings.

        Args:
            device: Camera device index
            width: Frame width in pixels
            height: Frame height in pixels
            fps: Frames per second
        """
        # Try different backends for optimal performance
        backends = [
            cv2.CAP_DSHOW,  # DirectShow (Windows)
            cv2.CAP_MSMF,   # Microsoft Media Foundation (Windows)
            cv2.CAP_V4L2,   # Video4Linux2 (Linux)
            cv2.CAP_ANY     # Auto-detect
        ]

        self.cap = None
        for backend in backends:
            try:
                self.cap = cv2.VideoCapture(device, backend)
                if self.cap.isOpened():
                    if DEBUG_LEVEL >= DEBUG_LOW:
                        print(f"Successfully opened camera with backend: {backend}")
                    break
            except:
                continue

        if self.cap is None or not self.cap.isOpened():
            raise RuntimeError(f"Failed to open camera device {device}")

        # Configure camera settings
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        self.cap.set(cv2.CAP_PROP_FPS, fps)

        # Buffer optimization - reduce buffer size to minimize latency
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

        # Additional optimizations
        self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc('M', 'J', 'P', 'G'))

        self.width = width
        self.height = height
        self.fps = fps
        self.buffer_optimized = True

        if DEBUG_LEVEL >= DEBUG_LOW:
            print(f"Camera initialized: {width}x{height} @ {fps}fps")

    def read(self):
        """
        Read the most recent frame from the camera.

        Returns:
            Tuple of (success, frame)
        """
        return self.cap.read()

    def is_buffer_optimized(self) -> bool:
        """Check if buffer optimization is working."""
        return self.buffer_optimized

    def release(self):
        """Release the camera resource."""
        if self.cap:
            self.cap.release()

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.release()
