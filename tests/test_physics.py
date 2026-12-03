import pytest

from roboforge.core.models import RobotConfig
from roboforge.core.physics_engine import FIXED_DT, PhysicsEngine

@pytest.fixture
def empty_level():
    """Provide an isolated world without obstacles or a goal."""
    return {
        "size": (900.0, 540.0),
        "robot_start": (140.0, 270.0),
        "robot_angle": 0.0,
        "obstacles": (),
        "goal": None,
    }

def advance(engine, steps=30):
    """Advance a deterministic number of fixed physics steps."""
    for _ in range(steps):
        engine.step(FIXED_DT)

def test_default_config():
    config = RobotConfig()

    assert config.name == "Scout-01"
    assert config.wheels is True
    assert config.battery is True
    assert config.front_sensor is True
    assert config.motor_power == 1.0


@pytest.mark.parametrize("power", [0.5, 1.0, 1.5])
def test_valid_motor_power(power):
    config = RobotConfig(motor_power=power)

    assert config.motor_power == power


@pytest.mark.parametrize(
    "power",
    [0.4, 1.6, float("nan"), float("inf"), float("-inf")],
)
def test_invalid_motor_power(power):
    with pytest.raises(ValueError):
        RobotConfig(motor_power=power)


@pytest.mark.parametrize("drive", [-1.0, 1.0])
def test_drive_moves_in_expected_direction(empty_level, drive):
    engine = PhysicsEngine(RobotConfig(), empty_level)
    initial_x = engine.get_snapshot()["robot"]["position"][0]

    engine.set_controls(drive, 0.0)
    advance(engine)

    robot = engine.get_snapshot()["robot"]

    # Multiplying by the command sign checks forward and reverse.
    assert (robot["position"][0] - initial_x) * drive > 0.0
    assert robot["velocity"][0] * drive > 0.0


@pytest.mark.parametrize("turn", [-1.0, 1.0])
def test_turn_changes_angular_motion(empty_level, turn):
    engine = PhysicsEngine(RobotConfig(), empty_level)

    engine.set_controls(0.0, turn)
    advance(engine)

    robot = engine.get_snapshot()["robot"]

    assert robot["angle"] * turn > 0.0
    assert robot["angular_velocity"] * turn > 0.0


def test_zero_controls_leave_stationary_robot_still(empty_level):
    engine = PhysicsEngine(RobotConfig(), empty_level)

    engine.set_controls(0.0, 0.0)
    advance(engine)

    robot = engine.get_snapshot()["robot"]

    assert robot["position"] == pytest.approx((140.0, 270.0))
    assert robot["velocity"] == pytest.approx((0.0, 0.0))
    assert robot["angle"] == pytest.approx(0.0)
    assert robot["angular_velocity"] == pytest.approx(0.0)


@pytest.mark.parametrize("missing_component", ["wheels", "battery"])
def test_missing_component_disables_motors(empty_level, missing_component):
    config = RobotConfig(**{missing_component: False})
    engine = PhysicsEngine(config, empty_level)

    engine.set_controls(1.0, 1.0)
    advance(engine)

    robot = engine.get_snapshot()["robot"]

    assert robot["position"] == pytest.approx((140.0, 270.0))
    assert robot["velocity"] == pytest.approx((0.0, 0.0))
    assert robot["angle"] == pytest.approx(0.0)
    assert robot["angular_velocity"] == pytest.approx(0.0)


def test_motor_power_increases_acceleration(empty_level):
    weak_engine = PhysicsEngine(RobotConfig(motor_power=0.5), empty_level)
    strong_engine = PhysicsEngine(RobotConfig(motor_power=1.5), empty_level)

    weak_engine.set_controls(1.0, 0.0)
    strong_engine.set_controls(1.0, 0.0)

    # Keep the run short to avoid speed limits masking acceleration.
    advance(weak_engine, steps=10)
    advance(strong_engine, steps=10)

    weak_speed = weak_engine.get_snapshot()["robot"]["velocity"][0]
    strong_speed = strong_engine.get_snapshot()["robot"]["velocity"][0]

    assert strong_speed > weak_speed > 0.0


def test_reset_restores_pose_and_clears_controls(empty_level):
    engine = PhysicsEngine(RobotConfig(), empty_level)
    initial_robot = engine.get_snapshot()["robot"]

    engine.set_controls(1.0, 1.0)
    advance(engine)
    engine.reset()

    robot = engine.get_snapshot()["robot"]

    assert robot["position"] == pytest.approx(initial_robot["position"])
    assert robot["angle"] == pytest.approx(initial_robot["angle"])
    assert robot["velocity"] == pytest.approx((0.0, 0.0))
    assert robot["angular_velocity"] == pytest.approx(0.0)

    # Old commands must not restart movement after reset.
    advance(engine)
    robot = engine.get_snapshot()["robot"]

    assert robot["position"] == pytest.approx(initial_robot["position"])
    assert robot["angle"] == pytest.approx(initial_robot["angle"])
    assert robot["velocity"] == pytest.approx((0.0, 0.0))
    assert robot["angular_velocity"] == pytest.approx(0.0)


def test_reset_accepts_new_configuration(empty_level):
    engine = PhysicsEngine(RobotConfig(), empty_level)

    engine.reset(RobotConfig(battery=False))
    engine.set_controls(1.0, 1.0)
    advance(engine)

    robot = engine.get_snapshot()["robot"]

    assert engine.config.battery is False
    assert robot["velocity"] == pytest.approx((0.0, 0.0))
    assert robot["angular_velocity"] == pytest.approx(0.0)


def test_snapshot_is_independent_of_engine_state(empty_level):
    engine = PhysicsEngine(RobotConfig(), empty_level)
    snapshot = engine.get_snapshot()

    snapshot["robot"]["position"] = (999.0, 999.0)
    snapshot["config"]["battery"] = False

    current = engine.get_snapshot()

    assert current["robot"]["position"] == pytest.approx((140.0, 270.0))
    assert current["config"]["battery"] is True