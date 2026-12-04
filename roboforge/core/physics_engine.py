from copy import deepcopy
from dataclasses import replace
from math import isfinite, cos, radians

import pymunk

from roboforge.core.models import RobotConfig
from roboforge.core.levels import DEFAULT_LEVEL


FIXED_DT = 1.0 / 120.0
ROBOT_SIZE = (52.0, 32.0)
ROBOT_MASS = 2.0
MOTOR_FORCE = 800.0
TURN_TORQUE = 3500.0
SPACE_DAMPING = 0.05
MAX_LINEAR_SPEED = 250.0
MAX_ANGULAR_SPEED = 3.0
CONTACT_FRICTION = 0.7
WALL_RADIUS = 5.0
GRAB_RANGE = 50.0
GRAB_HALF_ANGLE = radians(30.0)
GRIP_MAX_FORCE = 20000.0
GRIP_MAX_TORQUE = 20000.0

class PhysicsEngine:
    """Manage physics independently of keyboard input and rendering"""

    def __init__(self, config: RobotConfig, level: dict | None = None) -> None:
        self.config = replace(config)
        self._level = deepcopy(DEFAULT_LEVEL if level is None else level)
        self._drive = 0.0
        self._turn = 0.0
        self._create_world()

    def _create_world(self) -> None:
        self._space = pymunk.Space()
        self._space.gravity = (0.0, 0.0)
        self._space.damping = SPACE_DAMPING
        self._walls = []
        self._obstacles = []
        self._crates = {}
        self._crate_images = {}
        self._crate_sizes = {}
        self._held_crate_id = None
        self._grip_constraints = ()
        self._goal_shape = None

        self._create_robot()
        self._create_level()
        self._create_crates()

    def _create_robot(self) -> None:
        moment = pymunk.moment_for_box(ROBOT_MASS, ROBOT_SIZE)
        self._robot_body = pymunk.Body(ROBOT_MASS, moment)
        self._robot_body.position = self._level["robot_start"]
        self._robot_body.angle = self._level.get("robot_angle", 0.0)

        self._robot_shape = pymunk.Poly.create_box(self._robot_body, ROBOT_SIZE)
        self._robot_shape.friction = CONTACT_FRICTION
        self._robot_shape.elasticity = 0.0

        self._space.add(self._robot_body, self._robot_shape)

    def _create_level(self) -> None:
        width, height = self._level["size"]
        inset = WALL_RADIUS

        wall_endpoints = (
            ((inset, inset), (width - inset, inset)),
            ((inset, height - inset), (width - inset, height - inset)),
            ((inset, inset), (inset, height - inset)),
            ((width - inset, inset), (width - inset, height - inset)),
        )
        wall_endpoints = self._level.get("walls", wall_endpoints)

        for start, end in wall_endpoints:
            wall = pymunk.Segment(self._space.static_body, start, end, WALL_RADIUS)
            wall.friction = CONTACT_FRICTION
            wall.elasticity = 0.0
            self._space.add(wall)
            self._walls.append(wall)

        for position, size in self._level["obstacles"]:
            body = pymunk.Body(body_type=pymunk.Body.STATIC)
            body.position = position
            shape = pymunk.Poly.create_box(body, size)
            shape.friction = CONTACT_FRICTION
            shape.elasticity = 0.0
            self._space.add(body, shape)
            self._obstacles.append(shape)

        goal = self._level.get("goal")
        if goal is not None:
            position, size = goal
            body = pymunk.Body(body_type=pymunk.Body.STATIC)
            body.position = position
            self._goal_shape = pymunk.Poly.create_box(body, size)
            self._goal_shape.sensor = True
            self._space.add(body, self._goal_shape)

    def _create_crates(self) -> None:
        """Create and register dynamic crates from the level data"""
        for crate in self._level.get("crates", ()):
            crate_id = crate["id"]

            if crate_id in self._crates:
                raise ValueError(f"Duplicate crate ID: {crate_id}")

            size = crate["size"]
            mass = crate["mass"]

            if not isfinite(mass) or mass <= 0.0:
                raise ValueError("Crate mass must be finite and positive")

            if len(size) != 2 or any(
                    not isfinite(value) or value <= 0.0 for value in size
            ):
                raise ValueError("Crate dimensions must be finite and positive")

            moment = pymunk.moment_for_box(mass, size)
            body = pymunk.Body(mass, moment)
            body.position = crate["position"]
            body.angle = crate.get("angle", 0.0)

            shape = pymunk.Poly.create_box(body, size)
            shape.friction = CONTACT_FRICTION
            shape.elasticity = 0.0

            self._crate_images[crate_id] = crate.get("image")
            self._crate_sizes[crate_id] = tuple(size)
            self._space.add(body, shape)
            self._crates[crate_id] = shape

    def is_carrying(self) -> bool:
        """Return whether a crate is attached"""
        return self._held_crate_id is not None

    def _grab_path_is_clear(self, start, target_shape) -> bool:
        """Check that no solid object blocks the path to the crate"""
        hits = self._space.segment_query(
            start,
            target_shape.body.position,
            0.0,
            pymunk.ShapeFilter()
        )

        return not any(
            hit.shape is not self._robot_shape
            and hit.shape is not target_shape
            and not hit.shape.sensor
            for hit in hits
        )

    def try_grab(self) -> bool:
        """Attach the nearest eligible crate and report success"""
        if self.is_carrying():
            return False

        if not self.config.gripper or not self.config.battery:
            return False

        front = self._robot_body.local_to_world((ROBOT_SIZE[0] / 2.0, 0.0))
        forward = self._robot_body.rotation_vector
        candidates = []

        for crate_id, shape in self._crates.items():
            offset = shape.body.position - front
            distance = offset.length

            if distance <= 0.0 or distance > GRAB_RANGE:
                continue

            # The dot product measures alignment with the forward direction
            alignment = forward.dot(offset / distance)
            if alignment < cos(GRAB_HALF_ANGLE):
                continue

            if not self._grab_path_is_clear(front, shape):
                continue

            candidates.append((distance, crate_id, shape))

        if not candidates:
            return False

        _, crate_id, shape = min(
            candidates,
            key=lambda candidate: (candidate[0], candidate[1])
        )
        crate_body = shape.body

        # Use the current position so grabbing does not teleport the crate
        pivot = pymunk.PivotJoint(
            self._robot_body,
            crate_body,
            tuple(crate_body.position)
        )
        pivot.max_force = GRIP_MAX_FORCE
        pivot.collide_bodies = False

        # Preserve the existing angle difference between robot and crate
        phase = crate_body.angle - self._robot_body.angle
        gear = pymunk.GearJoint(self._robot_body, crate_body, phase, 1.0)
        gear.max_force = GRIP_MAX_TORQUE
        gear.collide_bodies = False

        self._space.add(pivot, gear)
        self._grip_constraints = (pivot, gear)
        self._held_crate_id = crate_id

        self._robot_body.activate()
        crate_body.activate()
        return True

    def release(self) -> bool:
        """Detach the held crate without changing its pose or velocity"""
        if not self.is_carrying():
            return False

        crate_body = self._crates[self._held_crate_id].body
        self._space.remove(*self._grip_constraints)

        self._grip_constraints = ()
        self._held_crate_id = None

        self._robot_body.activate()
        crate_body.activate()
        return True

    def reset(self, config: RobotConfig | None = None) -> None:
        """Restore the initial world and clear controls"""
        if config is not None:
            self.config = replace(config)

        self._drive = 0.0
        self._turn = 0.0
        self._create_world()

    def set_controls(self, drive: float, turn: float) -> None:
        """Store normalized commands until reset or replaced"""
        if not isfinite(drive) or not isfinite(turn):
            raise ValueError("Controls must be finite numbers")

        self._drive = max(-1.0, min(1.0, drive))
        self._turn = max(-1.0, min(1.0, turn))

    def _apply_controls(self) -> None:
        if not self.config.wheels or not self.config.battery:
            self._robot_body.torque = 0.0
            return

        force = self._drive * MOTOR_FORCE * self.config.motor_power
        self._robot_body.apply_force_at_local_point((force, 0.0), (0.0, 0.0))
        turn_strength = TURN_TORQUE * (5.0 if self.is_carrying() else 1.0)
        self._robot_body.torque = self._turn * turn_strength

    def _limit_speeds(self) -> None:
        velocity = self._robot_body.velocity
        speed = velocity.length

        if speed > MAX_LINEAR_SPEED:
            self._robot_body.velocity = velocity * MAX_LINEAR_SPEED / speed

        angular_velocity = self._robot_body.angular_velocity
        self._robot_body.angular_velocity = max(
            -MAX_ANGULAR_SPEED, min(MAX_ANGULAR_SPEED, angular_velocity)
        )

    def step(self, dt: float) -> None:
        """Advance one physics step"""
        if not isfinite(dt) or dt <= 0.0:
            raise ValueError("dt must be finite and positive")

        self._apply_controls()
        self._space.step(dt)
        self._limit_speeds()

    def sense_front(self, max_distance: float = 140.0) -> float | None:
        """Measure obstacle distance from the robot's front edge"""
        if not isfinite(max_distance) or max_distance <= 0.0:
            raise ValueError("Sensor range must be finite and positive")

        if not self.config.front_sensor:
            return None

        front_offset = ROBOT_SIZE[0] / 2.0
        start = self._robot_body.local_to_world((front_offset, 0.0))
        end = self._robot_body.local_to_world((front_offset + max_distance, 0.0))

        hits = self._space.segment_query(start, end, 0.0, pymunk.ShapeFilter())

        distances = [
            max(0.0, hit.alpha * max_distance)
            for hit in hits
            if hit.shape is not self._robot_shape and not hit.shape.sensor
        ]

        return min(distances) if distances else None

    def goal_reached(self) -> bool:
        """Return whether the robot currently overlaps the goal"""
        if self._goal_shape is None:
            return False

        return any(
            hit.shape is self._robot_shape
            for hit in self._space.shape_query(self._goal_shape)
        )

    @staticmethod
    def _polygon_vertices(shape: pymunk.Poly) -> tuple:
        """Return world-space vertices as independent Python tuples"""
        return tuple(
            tuple(shape.body.local_to_world(vertex))
            for vertex in shape.get_vertices()
        )

    def get_snapshot(self) -> dict:
        """Return plain simulation data without live Pymunk objects"""
        goal_vertices = None
        if self._goal_shape is not None:
            goal_vertices = self._polygon_vertices(self._goal_shape)

        return {
            "world_size": tuple(self._level["size"]),
            "background": self._level.get("background"),
            "config": {
                "name": self.config.name,
                "wheels": self.config.wheels,
                "battery": self.config.battery,
                "front_sensor": self.config.front_sensor,
                "motor_power": self.config.motor_power,
                "gripper": self.config.gripper,
            },
            "robot": {
                "position": tuple(self._robot_body.position),
                "angle": self._robot_body.angle,
                "velocity": tuple(self._robot_body.velocity),
                "angular_velocity": self._robot_body.angular_velocity,
                "vertices": self._polygon_vertices(self._robot_shape),
            },
            "walls": tuple(
                {
                    "start": tuple(wall.body.local_to_world(wall.a)),
                    "end": tuple(wall.body.local_to_world(wall.b)),
                    "radius": wall.radius,
                }
                for wall in self._walls
            ),
            "obstacles": tuple(
                self._polygon_vertices(shape) for shape in self._obstacles
            ),
            "crates": tuple(
                {
                    "id": crate_id,
                    "position": tuple(shape.body.position),
                    "angle": shape.body.angle,
                    "velocity": tuple(shape.body.velocity),
                    "angular_velocity": shape.body.angular_velocity,
                    "vertices": self._polygon_vertices(shape),
                    "image": self._crate_images[crate_id],
                    "size": self._crate_sizes[crate_id],
                }
                for crate_id, shape in self._crates.items()
            ),
            "held_crate_id": self._held_crate_id,
            "goal": goal_vertices,
            "goal_reached": self.goal_reached(),
        }