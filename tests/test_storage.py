import json

import pytest

from roboforge.core.models import RobotConfig
from roboforge.core.storage import load_project, save_project


def test_project_round_trip(tmp_path):
    path = tmp_path / "robot.json"
    config = RobotConfig(name="Test", front_sensor=False, motor_power=1.2)
    program = [{"op": "DRIVE", "power": 0.7, "duration": 0.5}]
    save_project(path, config, program)
    assert load_project(path) == (config, program)


@pytest.mark.parametrize("contents", ["{", '{"schema_version": true}', '{"extra": NaN}'])
def test_invalid_file(tmp_path, contents):
    path = tmp_path / "invalid.json"
    path.write_text(contents, encoding="utf-8")
    with pytest.raises(ValueError, match="Could not load"):
        load_project(path)


def test_missing_file(tmp_path):
    with pytest.raises(ValueError, match="Could not load"):
        load_project(tmp_path / "missing.json")


def test_failed_save_keeps_previous_file(tmp_path):
    path = tmp_path / "robot.json"
    save_project(path, RobotConfig(), [])
    with pytest.raises(ValueError):
        save_project(path, RobotConfig(), [{"op": "JUMP"}])
    assert json.loads(path.read_text(encoding="utf-8"))["program"] == []


def test_legacy_project_defaults_gripper_to_false(tmp_path):
    path = tmp_path / "legacy.json"
    save_project(path, RobotConfig(gripper=True), [])
    data = json.loads(path.read_text(encoding="utf-8"))
    del data["robot"]["gripper"]
    path.write_text(json.dumps(data), encoding="utf-8")
    config, program, level_id = load_project(path, include_level=True)
    assert not config.gripper
    assert program == []
    assert level_id == "default"


def test_rejects_non_boolean_gripper(tmp_path):
    path = tmp_path / "project.json"
    save_project(path, RobotConfig(), [])
    data = json.loads(path.read_text(encoding="utf-8"))
    data["robot"]["gripper"] = 1
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match="booleans"):
        load_project(path)

def test_project_library_skips_invalid_files_and_rejects_external_ids(tmp_path):
    from roboforge.core.storage import ProjectLibrary

    library = ProjectLibrary(tmp_path)
    (tmp_path / "bad.json").write_text("{", encoding="utf-8")
    project_id = library.save("Original", RobotConfig(gripper=True), [{"op": "RELEASE"}], "garden")
    library.rename(project_id, "Renamed")
    records, invalid = library.list("name")
    assert invalid == 1
    assert [record["id"] for record in records] == [project_id]
    assert library.open(project_id) == ("Renamed", RobotConfig(gripper=True), [{"op": "RELEASE"}], "garden")
    with pytest.raises(ValueError):
        library.delete("../outside")
