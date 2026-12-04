from copy import deepcopy
from enum import Enum
from math import isfinite

ATOMIC_OPS = ("DRIVE", "TURN_LEFT", "TURN_RIGHT")
OPS = (*ATOMIC_OPS, "IF_OBSTACLE")
MAX_BLOCKS = 20


def bounded_number(value, low, high, field):
    if type(value) not in (int, float) or not low <= value <= high or not isfinite(value):
        raise ValueError(f"{field} must be a number from {low} to {high}.")
    return value


def validate_block(block, *, atomic=False):
    if not isinstance(block, dict):
        raise ValueError("A block must be an object.")
    op = block.get("op")
    if op in ATOMIC_OPS:
        bounded_number(block.get("power"), 0, 1, "Power")
        bounded_number(block.get("duration"), 0.1, 3, "Duration")
    elif op == "IF_OBSTACLE" and not atomic:
        bounded_number(block.get("distance"), 10, 140, "Distance")
        validate_block(block.get("then"), atomic=True)
        validate_block(block.get("else"), atomic=True)
    else:
        raise ValueError(f"Unsupported operation: {op!r}.")


def validate_program(program):
    if not isinstance(program, list) or len(program) > MAX_BLOCKS:
        raise ValueError(f"Expected a list of at most {MAX_BLOCKS} blocks.")
    for index, block in enumerate(program, start=1):
        try:
            validate_block(block)
        except ValueError as error:
            raise ValueError(f"Block {index}: {error}") from error


class State(str, Enum):
    IDLE = "IDLE"
    RUNNING = "RUNNING"
    PAUSED = "PAUSED"
    COMPLETED = "COMPLETED"
    ERROR = "ERROR"


class ProgramRunner:
    def __init__(self, instructions):
        validate_program(instructions)
        self.instructions = deepcopy(instructions)
        self.reset()

    def start(self):
        if self.state in (State.IDLE, State.PAUSED):
            self.state = State.RUNNING if self.instructions else State.COMPLETED

    def pause(self):
        if self.state == State.RUNNING:
            self.state = State.PAUSED

    def reset(self):
        self.state = State.IDLE
        self.index = 0
        self.elapsed = 0.0
        self.active = None
        self.error = ""

    def update(self, dt, engine):
        if self.state != State.RUNNING:
            return False
        if self.active is None:
            block = self.instructions[self.index]
            if block["op"] == "IF_OBSTACLE":
                if not engine.config.front_sensor:
                    engine.set_controls(0, 0)
                    self.error = "Install a front sensor to use IF_OBSTACLE."
                    self.state = State.ERROR
                    return False
                distance = engine.sense_front(block["distance"])
                block = block["then"] if distance is not None and distance <= block["distance"] else block["else"]
            self.active = block

        op = self.active["op"]
        power = self.active["power"]
        controls = {"DRIVE": (power, 0), "TURN_LEFT": (0, -power), "TURN_RIGHT": (0, power)}
        engine.set_controls(*controls[op])
        return True

    def finish_tick(self, dt, engine):
        if self.state != State.RUNNING or self.active is None:
            return
        self.elapsed += dt
        if self.elapsed + 1e-9 >= self.active["duration"]:
            engine.set_controls(0, 0)
            self.index += 1
            self.elapsed = 0.0
            self.active = None
            if self.index == len(self.instructions):
                self.state = State.COMPLETED
