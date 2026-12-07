"""Input control module using pydirectinput."""
import pydirectinput
import pyautogui
import time
from typing import Tuple, Optional, List
from autonauts_agent.config import config


class InputController:
    def __init__(self):
        self.move_duration = config.get('input.move_duration', 0.01)
        self.click_delay = config.get('input.click_delay', 0.05)
        self.key_delay = config.get('input.key_delay', 0.05)
        self.pause_between_actions = config.get('input.pause_between_actions', 0.1)
        self.failsafe = config.get('input.failsafe', True)
        self.failsafe_corner = tuple(config.get('input.failsafe_corner', [0, 0]))

        pydirectinput.PAUSE = self.pause_between_actions
        pydirectinput.FAILSAFE = self.failsafe

        # Disable pyautogui failsafe since we use pydirectinput
        pyautogui.FAILSAFE = False

    def move_to(self, x: int, y: int, duration: Optional[float] = None):
        """Move mouse to absolute screen coordinates."""
        dur = duration if duration is not None else self.move_duration
        pydirectinput.moveTo(x, y, duration=dur)

    def move_relative(self, dx: int, dy: int, duration: Optional[float] = None):
        """Move mouse relative to current position."""
        dur = duration if duration is not None else self.move_duration
        pydirectinput.moveRel(dx, dy, duration=dur)

    def click(self, x: Optional[int] = None, y: Optional[int] = None,
              button: str = 'left', clicks: int = 1, interval: Optional[float] = None):
        """Click at position (or current position if None)."""
        if x is not None and y is not None:
            self.move_to(x, y)
            time.sleep(self.click_delay)
        pydirectinput.click(x=x, y=y, button=button, clicks=clicks, interval=interval or self.click_delay)

    def right_click(self, x: Optional[int] = None, y: Optional[int] = None):
        """Right click at position."""
        self.click(x, y, button='right')

    def double_click(self, x: Optional[int] = None, y: Optional[int] = None):
        """Double click at position."""
        self.click(x, y, clicks=2, interval=self.click_delay)

    def drag(self, start_x: int, start_y: int, end_x: int, end_y: int,
             duration: float = 0.5, button: str = 'left'):
        """Drag from start to end position."""
        self.move_to(start_x, start_y)
        pydirectinput.mouseDown(button=button)
        time.sleep(0.05)
        pydirectinput.moveTo(end_x, end_y, duration=duration)
        pydirectinput.mouseUp(button=button)

    def key_down(self, key: str):
        """Press and hold key."""
        pydirectinput.keyDown(key)

    def key_up(self, key: str):
        """Release key."""
        pydirectinput.keyUp(key)

    def press(self, key: str, presses: int = 1, interval: Optional[float] = None):
        """Press key (or key combination like 'ctrl+c')."""
        pydirectinput.press(key, presses=presses, interval=interval or self.key_delay)

    def write(self, text: str, interval: Optional[float] = None):
        """Type text."""
        pydirectinput.write(text, interval=interval or self.key_delay)

    def hotkey(self, *keys: str):
        """Press key combination (e.g., 'ctrl', 'c')."""
        pydirectinput.hotkey(*keys)

    def scroll(self, clicks: int, x: Optional[int] = None, y: Optional[int] = None):
        """Scroll mouse wheel."""
        if x is not None and y is not None:
            self.move_to(x, y)
        pydirectinput.scroll(clicks)

    def get_position(self) -> Tuple[int, int]:
        """Get current mouse position."""
        return pydirectinput.position()

    def wait(self, seconds: float):
        """Wait for specified seconds."""
        time.sleep(seconds)


class GameInput:
    """High-level game-specific input actions."""

    def __init__(self, controller: InputController = None):
        self.ctrl = controller or InputController()
        self.window_offset = (0, 0)

    def set_window_offset(self, left: int, top: int):
        """Set window offset for relative coordinates."""
        self.window_offset = (left, top)

    def _abs(self, x: int, y: int) -> Tuple[int, int]:
        """Convert relative to absolute coordinates."""
        return (x + self.window_offset[0], y + self.window_offset[1])

    def move_to_world(self, world_x: int, world_y: int):
        """Move to world coordinates (right-click to walk)."""
        abs_x, abs_y = self._abs(world_x, world_y)
        self.ctrl.right_click(abs_x, abs_y)

    def interact_at(self, x: int, y: int):
        """Left-click to interact/punch at position."""
        abs_x, abs_y = self._abs(x, y)
        self.ctrl.click(abs_x, abs_y)

    def open_bot_programming(self, bot_index: int = 0):
        """Open bot programming panel for bot at index."""
        # This will need calibration for actual UI positions
        pass

    def select_bot(self, bot_index: int):
        """Select bot from list."""
        pass

    def add_instruction(self, instruction: str):
        """Add instruction to bot program."""
        pass

    def run_bot(self):
        """Start/stop bot execution."""
        pass

    def close_ui(self):
        """Close any open UI (press Escape)."""
        self.ctrl.press('escape')