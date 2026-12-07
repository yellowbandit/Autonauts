"""Bot programming module - visual programming for Autonauts bots."""
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from enum import Enum
import json


class InstructionType(Enum):
    MOVE_TO = "move_to"
    FIND_NEAREST = "find_nearest"
    USE_TOOL = "use_tool"
    REPEAT = "repeat"
    CONDITION = "condition"
    PUT_DOWN = "put_down"
    PICK_UP = "pick_up"
    WAIT = "wait"


@dataclass
class Instruction:
    type: InstructionType
    params: Dict[str, Any] = field(default_factory=dict)
    comment: str = ""

    def to_autonauts_format(self) -> str:
        """Convert to Autonauts bot programming format."""
        if self.type == InstructionType.MOVE_TO:
            target = self.params.get('target', 'Object')
            return f"move to: {target}"
        elif self.type == InstructionType.FIND_NEAREST:
            obj_type = self.params.get('object_type', 'Object')
            return f"find nearest: {obj_type}"
        elif self.type == InstructionType.USE_TOOL:
            tool = self.params.get('tool', 'Tool')
            target = self.params.get('target', 'Object')
            return f"use tool: {tool} on: {target}"
        elif self.type == InstructionType.REPEAT:
            count = self.params.get('count', 'forever')
            body = self.params.get('body', [])
            if isinstance(body, list):
                inner = '\n'.join(f"  {instr.to_autonauts_format()}" for instr in body)
                return f"repeat {count} times:\n{inner}"
            return f"repeat {count} times: {body}"
        elif self.type == InstructionType.PUT_DOWN:
            item = self.params.get('item', 'Item')
            return f"put down: {item}"
        elif self.type == InstructionType.PICK_UP:
            item = self.params.get('item', 'Item')
            return f"pick up: {item}"
        elif self.type == InstructionType.WAIT:
            duration = self.params.get('duration', 1)
            return f"wait: {duration}"
        return f"# {self.comment}"


@dataclass
class BotProgram:
    name: str = "Untitled Bot"
    instructions: List[Instruction] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

    def add_instruction(self, instruction: Instruction):
        self.instructions.append(instruction)

    def to_autonauts_format(self) -> str:
        """Export to Autonauts programming format."""
        lines = [self.name]
        for instr in self.instructions:
            lines.append(instr.to_autonauts_format())
        return '\n'.join(lines)

    def to_json(self) -> str:
        """Export to JSON."""
        data = {
            'name': self.name,
            'metadata': self.metadata,
            'instructions': [
                {
                    'type': instr.type.value,
                    'params': instr.params,
                    'comment': instr.comment
                }
                for instr in self.instructions
            ]
        }
        return json.dumps(data, indent=2)

    @classmethod
    def from_json(cls, json_str: str) -> 'BotProgram':
        """Load from JSON."""
        data = json.loads(json_str)
        program = cls(name=data.get('name', 'Untitled Bot'))
        program.metadata = data.get('metadata', {})
        for instr_data in data.get('instructions', []):
            instr = Instruction(
                type=InstructionType(instr_data['type']),
                params=instr_data.get('params', {}),
                comment=instr_data.get('comment', '')
            )
            program.add_instruction(instr)
        return program

    @classmethod
    def from_autonauts_text(cls, text: str) -> 'BotProgram':
        """Parse from Autonauts text format (basic parser)."""
        lines = text.strip().split('\n')
        if not lines:
            return cls()

        program = cls(name=lines[0].strip())
        for line in lines[1:]:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            # Simple parsing - would need more robust implementation
            instr = cls._parse_line(line)
            if instr:
                program.add_instruction(instr)
        return program

    @staticmethod
    def _parse_line(line: str) -> Optional[Instruction]:
        """Parse a single instruction line."""
        line_lower = line.lower()

        if line_lower.startswith('move to:'):
            target = line.split(':', 1)[1].strip()
            return Instruction(InstructionType.MOVE_TO, {'target': target})
        elif line_lower.startswith('find nearest:'):
            obj_type = line.split(':', 1)[1].strip()
            return Instruction(InstructionType.FIND_NEAREST, {'object_type': obj_type})
        elif line_lower.startswith('use tool:'):
            # "use tool: Axe on: Log"
            parts = line.split('on:')
            tool_part = parts[0].replace('use tool:', '').strip()
            target_part = parts[1].strip() if len(parts) > 1 else ''
            return Instruction(InstructionType.USE_TOOL, {'tool': tool_part, 'target': target_part})
        elif line_lower.startswith('repeat ') and 'times:' in line_lower:
            # "repeat 3 times: ..."
            count_part = line_lower.split('repeat ')[1].split(' times:')[0]
            body_part = line.split(':', 1)[1].strip() if ':' in line else ''
            count = count_part if count_part != 'forever' else -1
            return Instruction(InstructionType.REPEAT, {'count': count, 'body': body_part})
        elif line_lower.startswith('put down:'):
            item = line.split(':', 1)[1].strip()
            return Instruction(InstructionType.PUT_DOWN, {'item': item})
        elif line_lower.startswith('pick up:'):
            item = line.split(':', 1)[1].strip()
            return Instruction(InstructionType.PICK_UP, {'item': item})
        elif line_lower.startswith('wait:'):
            duration = line.split(':', 1)[1].strip()
            return Instruction(InstructionType.WAIT, {'duration': duration})

        return None


# Pre-defined bot programs
WOODCUTTER_PROGRAM = BotProgram(
    name="Woodcutter Bot",
    instructions=[
        Instruction(InstructionType.REPEAT, {'count': -1, 'body': [
            Instruction(InstructionType.FIND_NEAREST, {'object_type': 'Log'}),
            Instruction(InstructionType.MOVE_TO, {'target': 'Log'}),
            Instruction(InstructionType.REPEAT, {'count': 3, 'body': [
                Instruction(InstructionType.USE_TOOL, {'tool': 'Axe', 'target': 'Log'})
            ]}),
            Instruction(InstructionType.FIND_NEAREST, {'object_type': 'Storage'}),
            Instruction(InstructionType.MOVE_TO, {'target': 'Storage'}),
            Instruction(InstructionType.PUT_DOWN, {'item': 'Log'})
        ]})
    ]
)

MINER_PROGRAM = BotProgram(
    name="Miner Bot",
    instructions=[
        Instruction(InstructionType.REPEAT, {'count': -1, 'body': [
            Instruction(InstructionType.FIND_NEAREST, {'object_type': 'Stone'}),
            Instruction(InstructionType.MOVE_TO, {'target': 'Stone'}),
            Instruction(InstructionType.REPEAT, {'count': 5, 'body': [
                Instruction(InstructionType.USE_TOOL, {'tool': 'Pickaxe', 'target': 'Stone'})
            ]}),
            Instruction(InstructionType.FIND_NEAREST, {'object_type': 'Storage'}),
            Instruction(InstructionType.MOVE_TO, {'target': 'Storage'}),
            Instruction(InstructionType.PUT_DOWN, {'item': 'Stone'})
        ]})
    ]
)

BUILDER_PROGRAM = BotProgram(
    name="Builder Bot",
    instructions=[
        Instruction(InstructionType.REPEAT, {'count': -1, 'body': [
            Instruction(InstructionType.FIND_NEAREST, {'object_type': 'Blueprint'}),
            Instruction(InstructionType.MOVE_TO, {'target': 'Blueprint'}),
            Instruction(InstructionType.USE_TOOL, {'tool': 'Hammer', 'target': 'Blueprint'}),
            Instruction(InstructionType.FIND_NEAREST, {'object_type': 'Storage'}),
            Instruction(InstructionType.MOVE_TO, {'target': 'Storage'}),
            Instruction(InstructionType.PICK_UP, {'item': 'Plank'}),
            Instruction(InstructionType.MOVE_TO, {'target': 'Blueprint'}),
            Instruction(InstructionType.USE_TOOL, {'tool': 'Plank', 'target': 'Blueprint'})
        ]})
    ]
)

PREDEFINED_PROGRAMS = {
    'woodcutter': WOODCUTTER_PROGRAM,
    'miner': MINER_PROGRAM,
    'builder': BUILDER_PROGRAM
}


def get_program(name: str) -> Optional[BotProgram]:
    """Get predefined program by name."""
    return PREDEFINED_PROGRAMS.get(name.lower())


def list_programs() -> List[str]:
    """List available predefined programs."""
    return list(PREDEFINED_PROGRAMS.keys())