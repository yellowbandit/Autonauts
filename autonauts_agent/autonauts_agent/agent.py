"""Main agent class for Autonauts Agent."""
import time
import cv2
import logging
from typing import Optional
from autonauts_agent.config import config
from autonauts_agent.game.state import Game, get_game
from autonauts_agent.ui.overlay import DebugOverlay
from autonauts_agent.behavior.tree import BehaviorTree, create_woodcutting_bot, NodeStatus
from autonauts_agent.vision.matcher import UIDetector
from autonauts_agent.input.controller import InputController


logger = logging.getLogger(__name__)


class AutonautsAgent:
    def __init__(self, debug: bool = True):
        self.debug = debug
        self.running = False
        self.game: Game = get_game()
        self.overlay: Optional[DebugOverlay] = DebugOverlay() if debug else None
        self.ui_detector = UIDetector()
        self.behavior_tree: Optional[BehaviorTree] = None
        self.input = InputController()
        self._last_time = time.time()
        self._frame_count = 0

    def initialize(self) -> bool:
        """Initialize all systems."""
        logger.info("Initializing Autonauts Agent...")

        # Initialize game connection
        if not self.game.initialize():
            logger.error("Failed to initialize game connection")
            return False

        logger.info("Game connection established")

        # Create default behavior tree
        self.behavior_tree = create_woodcutting_bot()
        self.behavior_tree.context.game = self.game

        # Set window offset for input
        if self.game.window_rect:
            self.input.set_window_offset(self.game.window_rect[0], self.game.window_rect[1])

        logger.info("Autonauts Agent initialized successfully")
        return True

    def run(self):
        """Main agent loop."""
        self.running = True
        logger.info("Starting agent loop...")

        target_fps = config.get('capture.target_fps', 30)
        frame_time = 1.0 / target_fps

        while self.running:
            loop_start = time.time()

            # Update game state
            snapshot = self.game.update()

            # Update behavior tree
            if self.behavior_tree and self.game.is_in_game():
                delta = loop_start - self._last_time
                self.behavior_tree.tick(delta)

            # Update debug overlay
            if self.overlay and snapshot.frame is not None:
                self.overlay.update_fps()

                # Get UI detections
                detections = self.ui_detector.detect_all(snapshot.frame)

                # Draw overlay
                overlay_frame = self.overlay.draw(
                    snapshot.frame,
                    detections=detections,
                    game_state=snapshot.state.value,
                    bots=snapshot.bots,
                    mouse_pos=self.input.get_position()
                )
                self.overlay.show(overlay_frame)

            # Frame rate limiting
            elapsed = time.time() - loop_start
            sleep_time = frame_time - elapsed
            if sleep_time > 0:
                time.sleep(sleep_time)

            self._last_time = loop_start

        self.shutdown()

    def stop(self):
        """Stop the agent."""
        self.running = False
        if self.behavior_tree:
            self.behavior_tree.stop()

    def shutdown(self):
        """Clean shutdown."""
        logger.info("Shutting down...")
        self.game.shutdown()
        if self.overlay:
            self.overlay.close()
        cv2.destroyAllWindows()
        logger.info("Shutdown complete")