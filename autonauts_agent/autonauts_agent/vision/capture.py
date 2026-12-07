"""Screen capture module using dxcam for high-performance capture."""
import cv2
import numpy as np
import dxcam
from typing import Optional, Tuple, List
from autonauts_agent.config import config


class ScreenCapture:
    def __init__(self):
        self.camera = None
        self.window = None
        self.region = None
        self.target_fps = config.get('capture.target_fps', 30)
        self.color_format = config.get('capture.color_format', 'BGR')
        self._init_camera()

    def _init_camera(self):
        """Initialize dxcam camera."""
        try:
            self.camera = dxcam.create(output_color=self.color_format)
        except Exception as e:
            raise RuntimeError(f"Failed to initialize dxcam: {e}")

    def target_window(self, title: str = None, class_name: str = None) -> bool:
        """Target a specific window by title or class name."""
        if title is None:
            title = config.get('window.title', 'Autonauts')
        if class_name is None:
            class_name = config.get('window.class_name')

        import pygetwindow as gw
        windows = gw.getWindowsWithTitle(title)
        if not windows:
            fallback = config.get('window.fallback_title_contains', 'Autonauts')
            windows = [w for w in gw.getAllWindows() if fallback.lower() in w.title.lower()]

        if not windows:
            return False

        self.window = windows[0]
        self.window.activate()
        return True

    def set_region(self, region: Optional[Tuple[int, int, int, int]] = None):
        """Set capture region relative to window. None = full window."""
        self.region = region

    def start(self, region: Optional[Tuple[int, int, int, int]] = None) -> bool:
        """Start capturing."""
        if not self.window:
            if not self.target_window():
                return False

        if region:
            self.region = region
        elif config.get('capture.region'):
            rel_region = config.get('capture.region')
            self.region = self._relative_to_absolute(rel_region)

        if self.region:
            self.camera.start(region=self.region, target_fps=self.target_fps)
        else:
            rect = (self.window.left, self.window.top, self.window.right, self.window.bottom)
            self.camera.start(region=rect, target_fps=self.target_fps)
        return True

    def stop(self):
        """Stop capturing."""
        if self.camera:
            self.camera.stop()

    def get_frame(self) -> Optional[np.ndarray]:
        """Get latest frame as numpy array (BGR)."""
        if not self.camera:
            return None
        frame = self.camera.get_latest_frame()
        return frame

    def get_frame_rgb(self) -> Optional[np.ndarray]:
        """Get latest frame as RGB numpy array."""
        frame = self.get_frame()
        if frame is not None and self.color_format == 'BGR':
            return cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        return frame

    def _relative_to_absolute(self, rel_region: List[float]) -> Tuple[int, int, int, int]:
        """Convert relative region [x, y, w, h] (0-1) to absolute coordinates."""
        if not self.window:
            return (0, 0, 1920, 1080)
        w = self.window.width
        h = self.window.height
        x = int(self.window.left + rel_region[0] * w)
        y = int(self.window.top + rel_region[1] * h)
        rw = int(rel_region[2] * w)
        rh = int(rel_region[3] * h)
        return (x, y, x + rw, y + rh)

    def get_window_rect(self) -> Optional[Tuple[int, int, int, int]]:
        """Get window rectangle (left, top, right, bottom)."""
        if not self.window:
            return None
        return (self.window.left, self.window.top, self.window.right, self.window.bottom)

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.stop()