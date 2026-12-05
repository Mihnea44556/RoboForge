import pytest
import math

from roboforge.core.models import RobotConfig
from roboforge.core.physics_engine import FIXED_DT, PhysicsEngine
import roboforge.core.physics_engine as physics_module

def equipped_config(**changes):
    """Create an equipped robot with explicit per-test overrides"""
    values = {
        "wheels": True,
        "battery": True,
        "front_sensor": True
    }
    values.update(changes)
    return RobotConfig(**values)

@pytest.fixture
def empty_level():
    """Provide an isolated world without obstacles or a goal"""
    return {
        "size": (900.0, 540.0),
        "robot_start": (140.0, 270.0),
        "robot_angle": 0.0,
        "obstacles": (),
        "goal": None,
    }

def advance(engine, steps=30):
    """Advance a deterministic number of fixed physics steps"""
    for _ in range(steps):
        engine.step(FIXED_DT)


def test_default_config():
    config = RobotConfig()

    assert config.name == "Scout-01"
    assert config.wheels is False
    assert config.battery is False
    assert config.front_sensor is False
    assert config.gripper is False
    assert config.motor_power == 1.0


@pytest.mark.parametrize("power", [0.5, 1.0, 1.5])
def test_valid_motor_power(power):
    config = equipped_config(motor_power=power)

    assert config.motor_power == power


@pytest.mark.parametrize(
    "power",
    [0.4, 1.6, float("nan"), float("inf"), float("-inf")],
)
def test_invalid_motor_power(power):
    with pytest.raises(ValueError):
        equipped_config(motor_power=power)


@pytest.mark.parametrize("drive", [-1.0, 1.0])
def test_drive_moves_in_expected_direction(empty_level, drive):
    engine = PhysicsEngine(equipped_config(), empty_level)
    initial_x = engine.get_snapshot()["robot"]["position"][0]

    engine.set_controls(drive, 0.0)
    advance(engine)

    robot = engine.get_snapshot()["robot"]

    # Multiplying by the command sign checks forward and reverse
    assert (robot["position"][0] - initial_x) * drive > 0.0
    assert robot["velocity"][0] * drive > 0.0


@pytest.mark.parametrize("turn", [-1.0, 1.0])
def test_turn_changes_angular_motion(empty_level, turn):
    engine = PhysicsEngine(equipped_config(), empty_level)

    engine.set_controls(0.0, turn)
    advance(engine)

    robot = engine.get_snapshot()["robot"]

    assert robot["angle"] * turn > 0.0
    assert robot["angular_velocity"] * turn > 0.0


def test_zero_controls_leave_stationary_robot_still(empty_level):
    engine = PhysicsEngine(equipped_config(), empty_level)

    engine.set_controls(0.0, 0.0)
    advance(engine)

    robot = engine.get_snapshot()["robot"]

    assert robot["position"] == pytest.approx((140.0, 270.0))
    assert robot["velocity"] == pytest.approx((0.0, 0.0))
    assert robot["angle"] == pytest.approx(0.0)
    assert robot["angular_velocity"] == pytest.approx(0.0)


@pytest.mark.parametrize("missing_component", ["wheels", "battery"])
def test_missing_component_disables_motors(empty_level, missing_component):
    config = equipped_config(**{missing_component: False})
    engine = PhysicsEngine(config, empty_level)

    engine.set_controls(1.0, 1.0)
    advance(engine)

    robot = engine.get_snapshot()["robot"]

    assert robot["position"] == pytest.approx((140.0, 270.0))
    assert robot["velocity"] == pytest.approx((0.0, 0.0))
    assert robot["angle"] == pytest.approx(0.0)
    assert robot["angular_velocity"] == pytest.approx(0.0)


def test_motor_power_increases_acceleration(empty_level):
    weak_engine = PhysicsEngine(equipped_config(motor_power=0.5), empty_level)
    strong_engine = PhysicsEngine(equipped_config(motor_power=1.5), empty_level)

    weak_engine.set_controls(1.0, 0.0)
    strong_engine.set_controls(1.0, 0.0)

    # Keep the run short to avoid speed limits masking acceleration
    advance(weak_engine, steps=10)
    advance(strong_engine, steps=10)

    weak_speed = weak_engine.get_snapshot()["robot"]["velocity"][0]
    strong_speed = strong_engine.get_snapshot()["robot"]["velocity"][0]

    assert strong_speed > weak_speed > 0.0


def test_reset_restores_pose_and_clears_controls(empty_level):
    engine = PhysicsEngine(equipped_config(), empty_level)
    initial_robot = engine.get_snapshot()["robot"]

    engine.set_controls(1.0, 1.0)
    advance(engine)
    engine.reset()

    robot = engine.get_snapshot()["robot"]

    assert robot["position"] == pytest.approx(initial_robot["position"])
    assert robot["angle"] == pytest.approx(initial_robot["angle"])
    assert robot["velocity"] == pytest.approx((0.0, 0.0))
    assert robot["angular_velocity"] == pytest.approx(0.0)

    # Old commands must not restart movement after reset
    advance(engine)
    robot = engine.get_snapshot()["robot"]

    assert robot["position"] == pytest.approx(initial_robot["position"])
    assert robot["angle"] == pytest.approx(initial_robot["angle"])
    assert robot["velocity"] == pytest.approx((0.0, 0.0))
    assert robot["angular_velocity"] == pytest.approx(0.0)


def test_reset_accepts_new_configuration(empty_level):
    engine = PhysicsEngine(equipped_config(), empty_level)

    engine.reset(equipped_config(battery=False))
    engine.set_controls(1.0, 1.0)
    advance(engine)

    robot = engine.get_snapshot()["robot"]

    assert engine.config.battery is False
    assert robot["velocity"] == pytest.approx((0.0, 0.0))
    assert robot["angular_velocity"] == pytest.approx(0.0)


def test_snapshot_is_independent_of_engine_state(empty_level):
    engine = PhysicsEngine(equipped_config(), empty_level)
    snapshot = engine.get_snapshot()

    snapshot["robot"]["position"] = (999.0, 999.0)
    snapshot["config"]["battery"] = False

    current = engine.get_snapshot()

    assert current["robot"]["position"] == pytest.approx((140.0, 270.0))
    assert current["config"]["battery"] is True

def test_robot_cannot_cross_boundary_wall(empty_level):
    empty_level["robot_start"] = (820.0, 270.0)
    engine = PhysicsEngine(equipped_config(), empty_level)
    engine.set_controls(1.0, 0.0)

    for _ in range(360):
        engine.step(FIXED_DT)
        vertices = engine.get_snapshot()["robot"]["vertices"]

        # Right wall's inner surface is at x = 890
        # Allow a small amount of solver penetration
        assert max(x for x, y in vertices) <= 892.0

    assert engine.get_snapshot()["robot"]["position"][0] > 820.0


def test_robot_collides_with_static_obstacle(empty_level):
    empty_level["obstacles"] = (
        ((260.0, 270.0), (40.0, 120.0)),
    )
    engine = PhysicsEngine(equipped_config(), empty_level)
    initial_obstacles = engine.get_snapshot()["obstacles"]
    engine.set_controls(1.0, 0.0)

    for _ in range(360):
        engine.step(FIXED_DT)
        vertices = engine.get_snapshot()["robot"]["vertices"]

        # The obstacle's left edge is x = 240
        assert max(x for x, y in vertices) <= 242.0

    snapshot = engine.get_snapshot()
    assert snapshot["robot"]["position"][0] > 140.0
    assert snapshot["obstacles"] == initial_obstacles

def test_sensor_reports_known_distance(empty_level):
    empty_level["obstacles"] = (
        ((260.0, 270.0), (40.0, 80.0)),
    )
    engine = PhysicsEngine(equipped_config(), empty_level)

    # Robot front: 140 + 26 = 166
    # Obstacle front-facing edge: 260 - 20 = 240
    assert engine.sense_front() == pytest.approx(74.0, abs=0.1)

def test_sensor_respects_maximum_range(empty_level):
    empty_level["obstacles"] = (
        ((260.0, 270.0), (40.0, 80.0)),
    )
    engine = PhysicsEngine(equipped_config(), empty_level)

    assert engine.sense_front(max_distance=50.0) is None
    assert engine.sense_front(max_distance=100.0) == pytest.approx(
        74.0, abs=0.1
    )

def test_clear_sensor_ignores_robot_itself(empty_level):
    engine = PhysicsEngine(equipped_config(), empty_level)

    # Boundary walls are outside the default sensor range
    assert engine.sense_front() is None

def test_sensor_follows_robot_orientation(empty_level):
    empty_level["robot_angle"] = math.pi / 2
    empty_level["obstacles"] = (
        ((140.0, 390.0), (80.0, 40.0)),
    )
    engine = PhysicsEngine(equipped_config(), empty_level)

    # Facing downward: front y = 296, obstacle top y = 370
    assert engine.sense_front() == pytest.approx(74.0, abs=0.1)

def test_missing_sensor_returns_none(empty_level):
    empty_level["obstacles"] = (
        ((260.0, 270.0), (40.0, 80.0)),
    )
    engine = PhysicsEngine(
        equipped_config(front_sensor=False),
        empty_level,
    )

    assert engine.sense_front() is None

def test_sensor_ignores_goal_region(empty_level):
    empty_level["goal"] = ((220.0, 270.0), (40.0, 80.0))
    engine = PhysicsEngine(equipped_config(), empty_level)

    assert engine.sense_front() is None

def test_goal_requires_actual_robot_overlap(empty_level):
    empty_level["goal"] = ((260.0, 270.0), (40.0, 80.0))
    engine = PhysicsEngine(equipped_config(), empty_level)

    assert engine.goal_reached() is False

    engine.set_controls(1.0, 0.0)

    for _ in range(360):
        engine.step(FIXED_DT)
        if engine.goal_reached():
            break
    else:
        pytest.fail("Robot never reached the goal")

    # Goal left edge is 240. The robot's center can remain outside
    # while its front overlaps, so checking only the center is wrong
    robot = engine.get_snapshot()["robot"]
    assert robot["position"][0] < 240.0
    assert max(x for x, y in robot["vertices"]) >= 240.0

    # A sensor goal must not prevent the robot from driving through
    advance(engine, steps=240)
    assert engine.get_snapshot()["robot"]["position"][0] > 306.0
    assert engine.goal_reached() is False

    engine.reset()
    assert engine.goal_reached() is False

def test_level_without_goal_reports_false(empty_level):
    engine = PhysicsEngine(equipped_config(), empty_level)

    assert engine.goal_reached() is False

@pytest.mark.parametrize(
    "drive, turn",
    [
        (1.0, 0.0),
        (-1.0, 0.0),
        (0.0, 1.0),
        (0.0, -1.0),
        (1.0, 1.0),
    ],
)
def test_speed_limits_and_finite_state(empty_level, monkeypatch, drive, turn):
    # Lower the limits so the test actually exercises the limiter
    # Default damping may prevent the robot reaching normal limits
    monkeypatch.setattr(physics_module, "MAX_LINEAR_SPEED", 30.0)
    monkeypatch.setattr(physics_module, "MAX_ANGULAR_SPEED", 0.5)

    engine = PhysicsEngine(equipped_config(), empty_level)
    engine.set_controls(drive, turn)

    for _ in range(240):
        engine.step(FIXED_DT)
        robot = engine.get_snapshot()["robot"]
        speed = math.hypot(*robot["velocity"])

        values = (
            *robot["position"],
            *robot["velocity"],
            robot["angle"],
            robot["angular_velocity"],
        )
        assert all(math.isfinite(value) for value in values)
        assert speed <= 30.0 + 1e-6
        assert abs(robot["angular_velocity"]) <= 0.5 + 1e-6

    if drive != 0.0:
        assert speed == pytest.approx(30.0)
    if turn != 0.0:
        assert abs(robot["angular_velocity"]) == pytest.approx(0.5)

@pytest.fixture
def crate_level(empty_level):
    empty_level["crates"] = (
        {
            "id": "crate-1",
            "position": (240.0, 270.0),
            "size": (40.0, 40.0),
            "mass": 3.0,
            "angle": 0.0,
        },
    )
    return empty_level


def test_level_without_crates(empty_level):
    engine = PhysicsEngine(equipped_config(), empty_level)

    assert engine.get_snapshot()["crates"] == ()


def test_robot_pushes_crate(crate_level):
    engine = PhysicsEngine(equipped_config(), crate_level)
    engine.set_controls(1.0, 0.0)

    for _ in range(240):
        engine.step(FIXED_DT)
        snapshot = engine.get_snapshot()
        robot_front = max(x for x, y in snapshot["robot"]["vertices"])
        crate_left = min(x for x, y in snapshot["crates"][0]["vertices"])

        # Allow small collision solver penetration
        assert robot_front <= crate_left + 2.0

    crate = snapshot["crates"][0]
    assert crate["position"][0] > 245.0
    assert crate["velocity"][0] > 0.0


def test_sensor_detects_crate(crate_level):
    engine = PhysicsEngine(equipped_config(), crate_level)

    # Crate left edge 220 minus robot front 166
    assert engine.sense_front() == pytest.approx(54.0, abs=0.1)


def test_reset_restores_crate(crate_level):
    engine = PhysicsEngine(equipped_config(), crate_level)
    engine.set_controls(1.0, 0.0)
    advance(engine, steps=240)

    assert engine.get_snapshot()["crates"][0]["position"][0] > 245.0

    engine.reset()
    advance(engine)

    crate = engine.get_snapshot()["crates"][0]
    assert crate["position"] == pytest.approx((240.0, 270.0))
    assert crate["angle"] == pytest.approx(0.0)
    assert crate["velocity"] == pytest.approx((0.0, 0.0))
    assert crate["angular_velocity"] == pytest.approx(0.0)


def test_crate_snapshot_is_independent(crate_level):
    engine = PhysicsEngine(equipped_config(), crate_level)
    snapshot = engine.get_snapshot()
    snapshot["crates"][0]["position"] = (999.0, 999.0)

    assert engine.get_snapshot()["crates"][0]["position"] == pytest.approx(
        (240.0, 270.0)
    )


def test_duplicate_crate_ids_rejected(crate_level):
    crate = crate_level["crates"][0]
    crate_level["crates"] = (crate, dict(crate))

    with pytest.raises(ValueError, match="Duplicate crate ID"):
        PhysicsEngine(equipped_config(), crate_level)

@pytest.fixture
def grab_level(crate_level):
    # Place the crate center 44 units ahead of the robot's front
    crate_level["crates"][0]["position"] = (210.0, 270.0)
    return crate_level


def test_gripper_absent_by_default():
    assert RobotConfig().gripper is False


def test_grab_attaches_without_teleporting(grab_level):
    engine = PhysicsEngine(equipped_config(gripper=True), grab_level)
    before = engine.get_snapshot()["crates"][0]["position"]

    assert engine.try_grab() is True
    assert engine.is_carrying() is True

    snapshot = engine.get_snapshot()
    assert snapshot["held_crate_id"] == "crate-1"
    assert snapshot["crates"][0]["position"] == pytest.approx(before)

    # A second grab must not create another attachment
    assert engine.try_grab() is False


@pytest.mark.parametrize(
    "config",
    [
        equipped_config(gripper=False),
        equipped_config(gripper=True, battery=False),
    ]
)
def test_grab_requires_gripper_and_battery(grab_level, config):
    engine = PhysicsEngine(config, grab_level)

    assert engine.try_grab() is False
    assert engine.is_carrying() is False


@pytest.mark.parametrize(
    "position",
    [
        (250.0, 270.0),
        (190.0, 310.0),
    ]
)
def test_grab_rejects_out_of_range_or_sideways_crate(grab_level, position):
    grab_level["crates"][0]["position"] = position
    engine = PhysicsEngine(equipped_config(gripper=True), grab_level)

    assert engine.try_grab() is False


def test_grab_cannot_reach_through_obstacle(grab_level):
    grab_level["obstacles"] = (
        ((180.0, 270.0), (4.0, 80.0)),
    )
    engine = PhysicsEngine(equipped_config(gripper=True), grab_level)

    assert engine.try_grab() is False


def test_held_crate_follows_translation_and_rotation(grab_level):
    engine = PhysicsEngine(equipped_config(gripper=True), grab_level)
    assert engine.try_grab() is True

    engine.set_controls(1.0, 0.5)
    advance(engine, steps=120)

    snapshot = engine.get_snapshot()
    robot = snapshot["robot"]
    crate = snapshot["crates"][0]

    assert math.dist(robot["position"], (140.0, 270.0)) > 1.0
    assert robot["angle"] > 0.0

    # The initial crate offset is 70 units along robot-local +X
    expected_position = (
        robot["position"][0] + 70.0 * math.cos(robot["angle"]),
        robot["position"][1] + 70.0 * math.sin(robot["angle"]),
    )

    # Constraints allow small numerical errors
    assert math.dist(crate["position"], expected_position) < 2.0
    assert crate["angle"] == pytest.approx(robot["angle"], abs=0.05)


def test_release_preserves_crate_motion(grab_level):
    engine = PhysicsEngine(equipped_config(gripper=True), grab_level)
    assert engine.try_grab() is True

    engine.set_controls(1.0, 0.0)
    advance(engine, steps=60)
    before = engine.get_snapshot()["crates"][0]

    assert engine.release() is True
    assert engine.is_carrying() is False
    assert engine.get_snapshot()["held_crate_id"] is None

    after = engine.get_snapshot()["crates"][0]
    assert after["position"] == pytest.approx(before["position"])
    assert after["velocity"] == pytest.approx(before["velocity"])
    assert after["angle"] == pytest.approx(before["angle"])
    assert after["angular_velocity"] == pytest.approx(
        before["angular_velocity"]
    )

    assert engine.release() is False

    # With no attachment the robot can reverse away from the crate
    engine.set_controls(-1.0, 0.0)
    advance(engine, steps=120)

    snapshot = engine.get_snapshot()
    separation = math.dist(
        snapshot["robot"]["position"],
        snapshot["crates"][0]["position"]
    )
    assert separation > 75.0


def test_reset_while_carrying_restores_initial_state(grab_level):
    engine = PhysicsEngine(equipped_config(gripper=True), grab_level)
    assert engine.try_grab() is True

    engine.set_controls(1.0, 0.5)
    advance(engine, steps=60)
    engine.reset()
    advance(engine)

    snapshot = engine.get_snapshot()

    assert engine.is_carrying() is False
    assert engine.release() is False
    assert snapshot["held_crate_id"] is None
    assert snapshot["robot"]["position"] == pytest.approx((140.0, 270.0))
    assert snapshot["crates"][0]["position"] == pytest.approx((210.0, 270.0))
    assert snapshot["crates"][0]["velocity"] == pytest.approx((0.0, 0.0))

    # Grabbing should still work after rebuilding the world
    assert engine.try_grab() is True