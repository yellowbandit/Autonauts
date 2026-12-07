"""Behavior tree and FSM for bot automation."""
from abc import ABC, abstractmethod
from enum import Enum
from typing import List, Optional, Callable, Any, Dict
from dataclasses import dataclass, field
import time


class NodeStatus(Enum):
    SUCCESS = "success"
    FAILURE = "failure"
    RUNNING = "running"


class Node(ABC):
    def __init__(self, name: str = ""):
        self.name = name or self.__class__.__name__
        self.children: List['Node'] = []
        self.parent: Optional['Node'] = None

    def add_child(self, child: 'Node') -> 'Node':
        child.parent = self
        self.children.append(child)
        return child

    @abstractmethod
    def tick(self, context: 'BehaviorContext') -> NodeStatus:
        pass

    def reset(self):
        for child in self.children:
            child.reset()


class Composite(Node):
    def __init__(self, name: str = ""):
        super().__init__(name)
        self.current_child = 0

    def reset(self):
        super().reset()
        self.current_child = 0


class Sequence(Composite):
    """Run children in order, stop on first failure."""

    def tick(self, context: 'BehaviorContext') -> NodeStatus:
        while self.current_child < len(self.children):
            child = self.children[self.current_child]
            status = child.tick(context)

            if status == NodeStatus.RUNNING:
                return NodeStatus.RUNNING
            elif status == NodeStatus.FAILURE:
                self.current_child = 0
                return NodeStatus.FAILURE

            self.current_child += 1

        self.current_child = 0
        return NodeStatus.SUCCESS


class Selector(Composite):
    """Run children in order, stop on first success."""

    def tick(self, context: 'BehaviorContext') -> NodeStatus:
        while self.current_child < len(self.children):
            child = self.children[self.current_child]
            status = child.tick(context)

            if status == NodeStatus.RUNNING:
                return NodeStatus.RUNNING
            elif status == NodeStatus.SUCCESS:
                self.current_child = 0
                return NodeStatus.SUCCESS

            self.current_child += 1

        self.current_child = 0
        return NodeStatus.FAILURE


class Parallel(Composite):
    """Run all children, succeed if N succeed."""

    def __init__(self, name: str = "", success_threshold: int = 1):
        super().__init__(name)
        self.success_threshold = success_threshold

    def tick(self, context: 'BehaviorContext') -> NodeStatus:
        success_count = 0
        running_count = 0

        for child in self.children:
            status = child.tick(context)
            if status == NodeStatus.SUCCESS:
                success_count += 1
            elif status == NodeStatus.RUNNING:
                running_count += 1

        if success_count >= self.success_threshold:
            return NodeStatus.SUCCESS
        if running_count > 0:
            return NodeStatus.RUNNING
        return NodeStatus.FAILURE


class Decorator(Node):
    def __init__(self, name: str = "", child: Optional[Node] = None):
        super().__init__(name)
        if child:
            self.add_child(child)

    def tick(self, context: 'BehaviorContext') -> NodeStatus:
        if not self.children:
            return NodeStatus.FAILURE
        return self._decorate(self.children[0].tick(context))

    @abstractmethod
    def _decorate(self, status: NodeStatus) -> NodeStatus:
        pass


class Inverter(Decorator):
    """Invert success/failure."""

    def _decorate(self, status: NodeStatus) -> NodeStatus:
        if status == NodeStatus.SUCCESS:
            return NodeStatus.FAILURE
        elif status == NodeStatus.FAILURE:
            return NodeStatus.SUCCESS
        return NodeStatus.RUNNING


class Repeater(Decorator):
    """Repeat child N times or until failure."""

    def __init__(self, name: str = "", count: int = -1, child: Optional[Node] = None):
        super().__init__(name, child)
        self.count = count
        self.current = 0

    def reset(self):
        super().reset()
        self.current = 0

    def _decorate(self, status: NodeStatus) -> NodeStatus:
        if status == NodeStatus.SUCCESS:
            self.current += 1
            if self.count > 0 and self.current >= self.count:
                return NodeStatus.SUCCESS
            self.children[0].reset()
            return NodeStatus.RUNNING
        elif status == NodeStatus.FAILURE:
            return NodeStatus.FAILURE
        return NodeStatus.RUNNING


class Succeeder(Decorator):
    """Always return success."""

    def _decorate(self, status: NodeStatus) -> NodeStatus:
        return NodeStatus.SUCCESS


class Action(Node):
    """Leaf node that executes a function."""

    def __init__(self, name: str, func: Callable[['BehaviorContext'], NodeStatus]):
        super().__init__(name)
        self.func = func

    def tick(self, context: 'BehaviorContext') -> NodeStatus:
        return self.func(context)


class Condition(Node):
    """Leaf node that checks a condition."""

    def __init__(self, name: str, func: Callable[['BehaviorContext'], bool]):
        super().__init__(name)
        self.func = func

    def tick(self, context: 'BehaviorContext') -> NodeStatus:
        return NodeStatus.SUCCESS if self.func(context) else NodeStatus.FAILURE


@dataclass
class BehaviorContext:
    """Shared context for behavior tree execution."""
    game: Any = None
    frame: Any = None
    blackboard: Dict[str, Any] = field(default_factory=dict)
    delta_time: float = 0.0
    running: bool = True


class BehaviorTree:
    def __init__(self, root: Node):
        self.root = root
        self.context = BehaviorContext()

    def tick(self, delta_time: float = 0.0) -> NodeStatus:
        self.context.delta_time = delta_time
        return self.root.tick(self.context)

    def run(self, max_ticks: int = -1, tick_rate: float = 30.0):
        """Run behavior tree until completion or max_ticks."""
        import time
        tick_count = 0
        interval = 1.0 / tick_rate

        while self.context.running and (max_ticks < 0 or tick_count < max_ticks):
            start = time.time()
            status = self.tick(interval)
            elapsed = time.time() - start

            if status in (NodeStatus.SUCCESS, NodeStatus.FAILURE):
                self.root.reset()
                if max_ticks > 0:
                    break

            sleep_time = max(0, interval - elapsed)
            if sleep_time > 0:
                time.sleep(sleep_time)

            tick_count += 1

    def stop(self):
        self.context.running = False


# Game-specific behavior nodes
def create_find_nearest_action(object_type: str):
    """Create action to find nearest object of type."""
    def find_nearest(ctx: BehaviorContext) -> NodeStatus:
        # This would use vision to find objects
        # For now, placeholder
        ctx.blackboard[f'target_{object_type}'] = (100, 100)  # placeholder position
        return NodeStatus.SUCCESS
    return Action(f"FindNearest{object_type}", find_nearest)


def create_move_to_action():
    """Create action to move to target position."""
    def move_to(ctx: BehaviorContext) -> NodeStatus:
        # This would use game input to move
        target = ctx.blackboard.get('target')
        if target:
            # game_input.move_to_world(*target)
            return NodeStatus.SUCCESS
        return NodeStatus.FAILURE
    return Action("MoveTo", move_to)


def create_use_tool_action(tool: str, target: str):
    """Create action to use tool on target."""
    def use_tool(ctx: BehaviorContext) -> NodeStatus:
        # This would use game input to interact
        return NodeStatus.SUCCESS
    return Action(f"Use{tool}On{target}", use_tool)


def create_repeat_forever(root: Node) -> Node:
    """Wrap tree in infinite repeat."""
    repeater = Repeater("RepeatForever", count=-1)
    repeater.add_child(root)
    return repeater


# Example: Basic woodcutting bot program
def create_woodcutting_bot() -> BehaviorTree:
    """Create a basic woodcutting bot behavior tree."""
    root = Sequence("WoodcuttingBot")

    # Main loop
    loop = Sequence("MainLoop")
    loop.add_child(create_find_nearest_action("Tree"))
    loop.add_child(create_move_to_action())
    loop.add_child(create_use_tool_action("Axe", "Tree"))
    loop.add_child(create_use_tool_action("Axe", "Tree"))
    loop.add_child(create_use_tool_action("Axe", "Tree"))
    loop.add_child(create_find_nearest_action("Storage"))
    loop.add_child(create_move_to_action())
    # Add "put down" action

    root.add_child(create_repeat_forever(loop))

    return BehaviorTree(root)