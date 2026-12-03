from dataclasses import replace
from math import degrees

import pymunk

ROBOT_SIZE = (52, 32)
MOTOR_FORCE = 800
TURN_TORQUE = 4000
WORLD_SIZE = (900, 520)
OBSTACLES = [((530, 80), (530, 350)), ((280, 400), (660, 400))]
GOAL = (765, 185, 90, 110)
ROBOT_GROUP = 1


class PhysicsEngine:
    def __init__(self, config, level=None):
        if level not in (None, "default"):
            raise ValueError(f"Unknown level: {level}")
        self.reset(config)

    def reset(self, config=None):
        self.config = replace(config if config is not None else self.config)
        self.space = pymunk.Space()
        self.space.damping = 0.2
        mass = 2
        self.robot_body = pymunk.Body(mass, pymunk.moment_for_box(mass, ROBOT_SIZE))
        self.robot_body.position = (140, 260)
        robot = pymunk.Poly.create_box(self.robot_body, ROBOT_SIZE)
        robot.filter = pymunk.ShapeFilter(group=ROBOT_GROUP)
        self.space.add(self.robot_body, robot)

        width, height = WORLD_SIZE
        self.segments = [
            ((0, 0), (width, 0)), ((width, 0), (width, height)),
            ((width, height), (0, height)), ((0, height), (0, 0)), *OBSTACLES,
        ]
        for start, end in self.segments:
            wall = pymunk.Segment(self.space.static_body, start, end, 5)
            wall.friction = 0.7
            self.space.add(wall)

        self.crate_body = pymunk.Body(3, pymunk.moment_for_box(3, (40, 40)))
        self.crate_body.position = (390, 230)
        self.space.add(self.crate_body, pymunk.Poly.create_box(self.crate_body, (40, 40)))
        self.set_controls(0, 0)

    def set_controls(self, drive, turn):
        self.drive = max(-1, min(1, drive))
        self.turn = max(-1, min(1, turn))

    def step(self, dt):
        if self.config.wheels and self.config.battery:
            power = self.config.motor_power
            self.robot_body.torque = self.turn * TURN_TORQUE * power
            self.robot_body.apply_force_at_local_point((self.drive * MOTOR_FORCE * power, 0), (0, 0))
        self.space.step(dt)

    def sense_front(self, max_distance=140.0):
        if not self.config.front_sensor:
            return None
        start = self.robot_body.local_to_world((ROBOT_SIZE[0] / 2, 0))
        end = self.robot_body.local_to_world((ROBOT_SIZE[0] / 2 + max_distance, 0))
        hit = self.space.segment_query_first(start, end, 0, pymunk.ShapeFilter(group=ROBOT_GROUP))
        return None if hit is None else hit.alpha * max_distance

    def goal_reached(self):
        x, y = self.robot_body.position
        left, top, width, height = GOAL
        return left <= x <= left + width and top <= y <= top + height

    def get_snapshot(self):
        return {
            "robot": (tuple(self.robot_body.position), degrees(self.robot_body.angle)),
            "crate": (tuple(self.crate_body.position), degrees(self.crate_body.angle)),
            "segments": self.segments,
            "goal": GOAL,
        }
