"""Debug overlay UI using OpenCV."""
import cv2
import numpy as np
from typing import Optional, List, Dict, Any
from dataclasses import dataclass
from autonauts_agent.vision.matcher import Detection
from autonauts_agent.config import config


@dataclass
class DebugOverlay:
    enabled: bool = True
    show_fps: bool = True
    show_detections: bool = True
    show_mouse: bool = True
    window_name: str = "Autonauts Agent Debug"

    def __post_init__(self):
        self.enabled = config.get('debug.enabled', True)
        self.show_fps = config.get('debug.show_fps', True)
        self.show_detections = config.get('debug.show_detections', True)
        self.show_mouse = config.get('debug.show_mouse', True)
        self.window_name = config.get('debug.window_name', 'Autonauts Agent Debug')
        self._fps = 0.0
        self._frame_count = 0
        self._last_time = cv2.getTickCount()

    def update_fps(self):
        self._frame_count += 1
        current_time = cv2.getTickCount()
        elapsed = (current_time - self._last_time) / cv2.getTickFrequency()
        if elapsed >= 1.0:
            self._fps = self._frame_count / elapsed
            self._frame_count = 0
            self._last_time = current_time

    def draw(self, frame: np.ndarray,
             detections: Dict[str, List[Detection]] = None,
             game_state: str = "UNKNOWN",
             bots: List = None,
             mouse_pos: tuple = None) -> np.ndarray:
        """Draw debug overlay on frame."""
        if not self.enabled or frame is None:
            return frame

        self.update_fps()
        overlay = frame.copy()

        h, w = overlay.shape[:2]

        # Draw FPS
        if self.show_fps:
            cv2.putText(overlay, f"FPS: {self._fps:.1f}", (10, 30),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        # Draw game state
        cv2.putText(overlay, f"State: {game_state}", (10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)

        # Draw detections
        if self.show_detections and detections:
            colors = {
                'bot_panel': (255, 0, 0),
                'programming_panel': (0, 255, 0),
                'inventory': (0, 0, 255),
                'build_menu': (255, 255, 0),
                'bot_list': (255, 0, 255)
            }
            for name, dets in detections.items():
                color = colors.get(name, (255, 255, 255))
                for det in dets:
                    x, y, bw, bh = det.bbox
                    cv2.rectangle(overlay, (x, y), (x + bw, y + bh), color, 2)
                    label = f"{name}: {det.confidence:.2f}"
                    cv2.putText(overlay, label, (x, y - 5),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
                    # Draw center
                    cv2.circle(overlay, det.center, 5, color, -1)

        # Draw mouse position
        if self.show_mouse and mouse_pos:
            mx, my = mouse_pos
            if 0 <= mx < w and 0 <= my < h:
                cv2.circle(overlay, (mx, my), 10, (0, 255, 255), 2)
                cv2.putText(overlay, f"({mx}, {my})", (mx + 15, my - 10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)

        # Draw bot info
        if bots:
            y_offset = 90
            for bot in bots:
                text = f"Bot {bot.index}: {bot.name} ({'Running' if bot.is_running else 'Stopped'})"
                cv2.putText(overlay, text, (10, y_offset),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                y_offset += 25

        return overlay

    def show(self, frame: np.ndarray):
        """Display frame in debug window."""
        if not self.enabled or frame is None:
            return
        cv2.imshow(self.window_name, frame)
        cv2.waitKey(1)

    def close(self):
        """Close debug window."""
        cv2.destroyWindow(self.window_name)


# Global debug overlay
debug_overlay = DebugOverlay()