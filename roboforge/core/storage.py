import json
from dataclasses import asdict
from pathlib import Path
from tempfile import NamedTemporaryFile

from roboforge.core.levels import LEVELS
from roboforge.core.models import RobotConfig
from roboforge.core.programming import bounded_number, validate_program


def validate_project(data, *, include_level=False):
    if not isinstance(data, dict):
        raise ValueError("A project must be a JSON object.")
    if type(data.get("schema_version")) is not int or data["schema_version"] != 1:
        raise ValueError("Unsupported project schema version.")
    level_id = data.get("level_id")
    if not isinstance(level_id, str) or level_id not in LEVELS:
        raise ValueError("Unsupported project level.")
    robot = data.get("robot")
    if not isinstance(robot, dict):
        raise ValueError("Missing robot configuration.")
    name = robot.get("name")
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Robot name is required.")
    parts = {key: robot.get(key) for key in ("wheels", "battery", "front_sensor")}
    parts["gripper"] = robot.get("gripper", False)
    if any(type(value) is not bool for value in parts.values()):
        raise ValueError("Robot component flags must be booleans.")
    power = bounded_number(robot.get("motor_power"), 0.5, 1.5, "Motor power")
    program = data.get("program")
    validate_program(program)
    config = RobotConfig(name=name, motor_power=power, **parts)
    if include_level:
        return config, program, level_id
    return config, program


def reject_constant(token):
    raise ValueError(f"Invalid JSON number: {token}.")


def load_project(path, *, include_level=False):
    try:
        with Path(path).open(encoding="utf-8") as stream:
            return validate_project(json.load(stream, parse_constant=reject_constant), include_level=include_level)
    except (OSError, ValueError) as error:
        raise ValueError(f"Could not load project: {error}") from error


def save_project(path, config, program, *, level_id="default"):
    destination = Path(path)
    data = {"schema_version": 1, "level_id": level_id, "robot": asdict(config), "program": program}
    validate_project(data)
    temporary = None
    try:
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=destination.parent, delete=False) as stream:
            temporary = Path(stream.name)
            json.dump(data, stream, indent=2, allow_nan=False)
            stream.write("\n")
        temporary.replace(destination)
    except (OSError, ValueError) as error:
        raise ValueError(f"Could not save project: {error}") from error
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
