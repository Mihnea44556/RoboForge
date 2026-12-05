from types import SimpleNamespace

import pytest

from roboforge.core.programming import ProgramRunner, State, validate_program

DT = 1 / 120
DRIVE = {"op": "DRIVE", "power": 0.8, "duration": 0.1}
LEFT = {"op": "TURN_LEFT", "power": 0.5, "duration": 0.1}
CONDITIONAL = {"op": "IF_OBSTACLE", "distance": 90, "then": LEFT, "else": DRIVE}


class Engine:
    def __init__(self, sensor=True, distance=None):
        self.config = SimpleNamespace(front_sensor=sensor)
        self.distance = distance
        self.reads = 0
        self.controls = (0, 0)

    def set_controls(self, drive, turn):
        self.controls = drive, turn

    def sense_front(self, threshold):
        self.reads += 1
        return self.distance


@pytest.mark.parametrize("distance,controls", [(90, (0, -0.5)), (None, (0.8, 0))])
def test_conditional_is_read_once_and_has_exact_duration(distance, controls):
    engine = Engine(distance=distance)
    runner = ProgramRunner([CONDITIONAL])
    runner.start()
    for _ in range(12):
        assert runner.update(DT, engine)
        assert engine.controls == controls
        runner.finish_tick(DT, engine)
    assert engine.reads == 1
    assert engine.controls == (0, 0)
    assert runner.state == State.COMPLETED


def test_pause_preserves_progress():
    engine = Engine()
    runner = ProgramRunner([DRIVE, LEFT])
    runner.start()
    for _ in range(6):
        runner.update(DT, engine)
        runner.finish_tick(DT, engine)
    runner.pause()
    assert not runner.update(DT, engine)
    runner.finish_tick(DT, engine)
    assert runner.elapsed == pytest.approx(0.05)
    runner.start()
    for _ in range(6):
        runner.update(DT, engine)
        runner.finish_tick(DT, engine)
    assert runner.index == 1
    assert runner.update(DT, engine)
    assert engine.controls == (0, -0.5)


def test_missing_sensor_stops_before_tick():
    engine = Engine(sensor=False)
    runner = ProgramRunner([CONDITIONAL])
    runner.start()
    assert not runner.update(DT, engine)
    assert runner.state == State.ERROR
    assert engine.reads == 0


@pytest.mark.parametrize("program", [
    [dict(DRIVE, power=True)], [dict(DRIVE, duration=float("nan"))],
    [dict(CONDITIONAL, then=CONDITIONAL)], [DRIVE] * 21, [{"op": []}],
])
def test_invalid_program(program):
    with pytest.raises(ValueError):
        validate_program(program)

@pytest.mark.parametrize("op,gripper,battery,result,error", [
    ("GRAB", False, True, False, "gripper"),
    ("GRAB", True, False, False, "battery"),
    ("GRAB", True, True, False, "reachable crate"),
    ("RELEASE", True, True, False, "no crate"),
    ("RELEASE", True, False, True, ""),
])
def test_interaction_result(op, gripper, battery, result, error):
    from types import SimpleNamespace
    from unittest.mock import Mock

    runner = ProgramRunner([{"op": op}])
    engine = Mock(config=SimpleNamespace(gripper=gripper, battery=battery))
    method = engine.try_grab if op == "GRAB" else engine.release
    method.return_value = result
    runner.start()
    assert runner.update(1 / 120, engine) == result
    assert error in runner.error
    assert method.call_count == int(gripper and battery or op == "RELEASE")
    if result:
        runner.finish_tick(1 / 120, engine)
        assert runner.state == State.COMPLETED
    else:
        assert runner.state == State.ERROR
        assert runner.index == 0


def test_interactions_cannot_be_conditional_branches():
    with pytest.raises(ValueError):
        ProgramRunner([{"op": "IF_OBSTACLE", "distance": 50, "then": {"op": "GRAB"}, "else": {"op": "RELEASE"}}])
