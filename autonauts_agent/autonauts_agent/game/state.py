"""Game state detection and interaction."""
import cv2
import numpy as np
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from enum import Enum
from autonauts_agent.vision.capture import ScreenCapture
from autonauts_agent.vision.matcher import TemplateMatcher, UIDetector, Detection
from autonauts_agent.input.controller import InputController, GameInput
from autonauts_agent.config import config


class GameState(Enum):
    UNKNOWN = "unknown"
    MAIN_MENU = "main_menu"
    LOADING = "loading"
    IN_GAME = "in_game"
    PAUSED = "paused"
    BOT_PROGRAMMING = "bot_programming"
    BUILD_MENU = "build_menu"
    INVENTORY = "inventory"


@dataclass
class Bot:
    index: int
    name: str = ""
    position: Tuple[int, int] = (0, 0)
    program: List[str] = field(default_factory=list)
    is_running: bool = False
    energy: float = 100.0


@dataclass
class GameStateSnapshot:
    state: GameState = GameState.UNKNOWN
    frame: Optional[np.ndarray] = None
    bots: List[Bot] = field(default_factory=list)
    selected_bot: Optional[int] = None
    open_panels: List[str] = field(default_factory=list)
    cursor_position: Tuple[int, int] = (0, 0)
    timestamp: float = 0.0


class Game:
    def __init__(self):
        self.capture = ScreenCapture()
        self.matcher = TemplateMatcher()
        self.ui_detector = UIDetector()
        self.input = InputController()
        self.game_input = GameInput(self.input)
        self.state = GameState.UNKNOWN
        self.window_rect = None
        self._last_frame = None
        self._last_detections = {}

    def initialize(self) -> bool:
        """Initialize game connection."""
        if not self.capture.target_window():
            return False
        self.window_rect = self.capture.get_window_rect()
        if self.window_rect:
            self.game_input.set_window_offset(self.window_rect[0], self.window_rect[1])
        return self.capture.start()

    def update(self) -> GameStateSnapshot:
        """Capture frame and detect game state."""
        frame = self.capture.get_frame()
        if frame is None:
            return GameStateSnapshot(state=GameState.UNKNOWN)

        self._last_frame = frame
        self._detect_state(frame)
        self._detect_ui(frame)
        self._detect_bots(frame)

        snapshot = GameStateSnapshot(
            state=self.state,
            frame=frame,
            bots=self.bots,
            selected_bot=self.selected_bot,
            open_panels=self.open_panels,
            timestamp=cv2.getTickCount() / cv2.getTickFrequency()
        )
        return snapshot

    def _detect_state(self, frame: np.ndarray):
        """Detect high-level game state."""
        # Check for main menu
        if self.matcher.match(frame, 'main_menu.png'):
            self.state = GameState.MAIN_MENU
            return

        # Check for loading screen
        if self.matcher.match(frame, 'loading.png'):
            self.state = GameState.LOADING
            return

        # Check for pause menu
        if self.matcher.match(frame, 'pause_menu.png'):
            self.state = GameState.PAUSED
            return

        # Default to in-game
        self.state = GameState.IN_GAME

    def _detect_ui(self, frame: np.ndarray):
        """Detect open UI panels."""
        self._last_detections = self.ui_detector.detect_all(frame)
        self.open_panels = [name for name, dets in self._last_detections.items() if dets]

        # Update high-level state based on UI
        if 'bot_programming' in self.open_panels:
            self.state = GameState.BOT_PROGRAMMING
        elif 'build_menu' in self.open_panels:
            self.state = GameState.BUILD_MENU
        elif 'inventory' in self.open_panels:
            self.state = GameState.INVENTORY

    def _detect_bots(self, frame: np.ndarray):
        """Detect bots in the world."""
        # This would use template matching or object detection
        # For now, placeholder
        self.bots = []

    def is_in_game(self) -> bool:
        return self.state == GameState.IN_GAME

    def is_bot_programming_open(self) -> bool:
        return self.state == GameState.BOT_PROGRAMMING

    def wait_for_state(self, target_state: GameState, timeout: float = 10.0) -> bool:
        """Wait for specific game state."""
        import time
        start = time.time()
        while time.time() - start < timeout:
            self.update()
            if self.state == target_state:
                return True
            time.sleep(0.1)
        return False

    def close_all_ui(self):
        """Close all open UI panels."""
        self.game_input.close_ui()
        self.update()

    def get_frame(self) -> Optional[np.ndarray]:
        return self._last_frame

    def shutdown(self):
        self.capture.stop()


def get_game() -> 'Game':
    return Game()