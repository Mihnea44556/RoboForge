import json
from dataclasses import asdict
from datetime import datetime
from pathlib import Path
from uuid import UUID, uuid4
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


def save_project(path, config, program, *, level_id="default", project_name=None):
    destination = Path(path)
    data = {"schema_version": 1, "level_id": level_id, "robot": asdict(config), "program": program}
    if project_name is not None:
        data["project_name"] = project_name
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

class ProjectLibrary:
    def __init__(self, directory):
        self.directory = Path(directory).resolve()

    def _path(self, project_id):
        try:
            if UUID(project_id).hex != project_id:
                raise ValueError
        except (ValueError, TypeError, AttributeError) as error:
            raise ValueError("Invalid project ID.") from error
        path = self.directory / f"{project_id}.json"
        if path.is_symlink() or path.resolve().parent != self.directory:
            raise ValueError("Project file is outside the project directory.")
        return path

    def _read(self, project_id):
        path = self._path(project_id)
        with path.open(encoding="utf-8") as file:
            data = json.load(file, parse_constant=reject_constant)
        config, program, level = validate_project(data, include_level=True)
        name = data.get("project_name")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Missing project name.")
        return name, config, program, level

    def list(self, sort):
        records = []
        invalid = 0
        for path in self.directory.glob("*.json"):
            try:
                name, config, program, level = self._read(path.stem)
                updated = path.stat().st_mtime
            except (OSError, ValueError):
                invalid += 1
                continue
            records.append({
                "id": path.stem, "name": name, "robot": config.name,
                "blocks": len(program), "level": level, "gripper": config.gripper,
                "updated": datetime.fromtimestamp(updated).strftime("%Y-%m-%d %H:%M"),
                "timestamp": updated,
            })
        if sort == "name":
            records.sort(key=lambda project: (project["name"].casefold(), project["id"]))
        else:
            records.sort(key=lambda project: (-project["timestamp"], project["id"]))
        return records, invalid

    def save(self, name, config, program, level, project_id=None):
        name = name.strip()
        if not name or len(name) > 24:
            raise ValueError("Use a project name of 1 to 24 characters.")
        if project_id is None:
            project_id = uuid4().hex
        else:
            self._read(project_id)
        self.directory.mkdir(parents=True, exist_ok=True)
        save_project(self._path(project_id), config, program, level_id=level, project_name=name)
        return project_id

    def open(self, project_id):
        return self._read(project_id)

    def rename(self, project_id, name):
        _, config, program, level = self._read(project_id)
        self.save(name, config, program, level, project_id)

    def delete(self, project_id):
        self._path(project_id).unlink()
