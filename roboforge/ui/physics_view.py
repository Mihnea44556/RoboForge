import math
from pathlib import Path
import pygame

from roboforge.core.physics_engine import PhysicsEngine

BACKGROUND_COLOR = (22, 24, 30)
WORLD_COLOR = (30, 34, 42)
GRID_COLOR = (42, 47, 56)
WALL_COLOR = (180, 180, 180)
OBSTACLE_COLOR = (160, 100, 60)
GOAL_COLOR = (40, 100, 60)
GOAL_REACHED_COLOR = (60, 200, 90)
TEXT_COLOR = (235, 235, 235)
CRATE_COLOR = (190, 140, 70)
GRAPHICS_DIR = Path(__file__).resolve().parent.parent / "assets" / "graphics"
MAPS_DIR = Path(__file__).resolve().parent.parent / "assets" / "maps"

ROBOT_ART_SCALE = 4
ROBOT_CANVAS_SIZE = (144, 88)

GRID_SPACING = 50
VIEW_PADDING = 12

class PhysicsView:
    """Draw engine snapshots inside a viewport without advancing physics"""

    def __init__(self, rect: pygame.Rect) -> None:
        self.rect = rect.copy()
        self._scale = 1.0
        self._offset = (0.0, 0.0)
        self._font = None
        self._robot_assets = None
        self._robot_image = None
        self._robot_image_key = None
        self._background_name = None
        self._background_image = None
        self._background_scaled = None
        self._background_size = None
        self._crate_images = {}
        self._scaled_crate_images = {}

    def _update_transform(self, world_size) -> None:
        """Fit and center the world while preserving its proportions"""
        world_width, world_height = world_size
        available_width = max(1, self.rect.width - 2 * VIEW_PADDING)
        available_height = max(1, self.rect.height - 2 * VIEW_PADDING)

        self._scale = min(
            available_width / world_width,
            available_height / world_height,
        )

        self._offset = (
            self.rect.centerx - world_width * self._scale / 2,
            self.rect.centery - world_height * self._scale / 2,
        )

    def _world_to_screen(self, point) -> tuple[int, int]:
        """Convert a world point to a screen point"""
        x, y = point
        offset_x, offset_y = self._offset

        return (
            round(offset_x + x * self._scale),
            round(offset_y + y * self._scale),
        )

    def _draw_polygon(self, surface, color, vertices) -> None:
        points = [self._world_to_screen(vertex) for vertex in vertices]
        pygame.draw.polygon(surface, color, points)

    def _draw_background(self, surface, world_size) -> None:
        world_width, world_height = world_size
        world_vertices = (
            (0, 0),
            (world_width, 0),
            (world_width, world_height),
            (0, world_height),
        )
        self._draw_polygon(surface, WORLD_COLOR, world_vertices)

        for x in range(0, math.ceil(world_width), GRID_SPACING):
            start = self._world_to_screen((x, 0))
            end = self._world_to_screen((x, world_height))
            pygame.draw.line(surface, GRID_COLOR, start, end)

        for y in range(0, math.ceil(world_height), GRID_SPACING):
            start = self._world_to_screen((0, y))
            end = self._world_to_screen((world_width, y))
            pygame.draw.line(surface, GRID_COLOR, start, end)

    def _draw_walls(self, surface, walls) -> None:
        for wall in walls:
            start = self._world_to_screen(wall["start"])
            end = self._world_to_screen(wall["end"])
            radius = max(1, round(wall["radius"] * self._scale))
            width = max(1, round(wall["radius"] * 2 * self._scale))

            pygame.draw.line(surface, WALL_COLOR, start, end, width)
            pygame.draw.circle(surface, WALL_COLOR, start, radius)
            pygame.draw.circle(surface, WALL_COLOR, end, radius)

    def _load_robot_assets(self) -> None:
        """Load component artwork once after the display is initialized"""
        filenames = {
            "chassis": "chassis.png",
            "wheel": "wheel_side_view.png",
            "battery": "battery.png",
            "sensor": "front_sensor.png",
            "gripper_open": "gripper_open.png",
            "gripper_closed": "gripper_closed.png"
        }

        self._robot_assets = {}

        for name, filename in filenames.items():
            image = pygame.image.load(
                str(GRAPHICS_DIR / filename)
            ).convert_alpha()

            bounds = image.get_bounding_rect()
            if bounds.width == 0 or bounds.height == 0:
                raise ValueError(f"Empty component image: {filename}")

            self._robot_assets[name] = image.subsurface(bounds).copy()

        # Align the tire length with robot-local X
        self._robot_assets["wheel"] = pygame.transform.rotate(
            self._robot_assets["wheel"],
            90
        )

        # Rotate the sensor's mounting edge toward the chassis
        self._robot_assets["sensor"] = pygame.transform.rotate(
            self._robot_assets["sensor"],
            -90
        )

    def _compose_robot(self, config, carrying) -> pygame.Surface:
        """Build a right-facing robot with its body center at canvas center"""
        factor = ROBOT_ART_SCALE
        canvas = pygame.Surface(
            (
                ROBOT_CANVAS_SIZE[0] * factor,
                ROBOT_CANVAS_SIZE[1] * factor
            ),
            pygame.SRCALPHA
        )

        center_x = canvas.get_width() / 2
        center_y = canvas.get_height() / 2

        def place(name, size, offset=(0.0, 0.0)):
            image = pygame.transform.smoothscale(
                self._robot_assets[name],
                (
                    max(1, round(size[0] * factor)),
                    max(1, round(size[1] * factor))
                )
            )
            rect = image.get_rect(
                center=(
                    round(center_x + offset[0] * factor),
                    round(center_y + offset[1] * factor)
                )
            )
            canvas.blit(image, rect)

        place("chassis", (52.0, 32.0))

        if config["wheels"]:
            for x in (-15.0, 15.0):
                for y in (-12.0, 12.0):
                    place("wheel", (16.0, 7.0), (x, y))

        if config["battery"]:
            place("battery", (19.0, 16.0), (-5.0, 0.0))

        if config["front_sensor"]:
            place("sensor", (8.0, 14.0), (22.0, -6.0))

        if config.get("gripper", False):
            name = "gripper_closed" if carrying else "gripper_open"
            original = self._robot_assets[name]

            # Preserve the image proportions while using a common jaw length
            width = 40.0
            height = width * original.get_height() / original.get_width()

            # The base sits at local X = 24 and the jaws extend forward
            place(name, (width, height), (24.0 + width / 2, 0.0))

        return canvas

    def _draw_map_image(self, surface, snapshot) -> None:
        """Draw the map artwork using the same transform as physical objects"""
        name = snapshot["background"]

        if name != self._background_name:
            self._background_image = pygame.image.load(
                str(MAPS_DIR / name)
            ).convert_alpha()
            self._background_name = name
            self._background_scaled = None

        width, height = snapshot["world_size"]
        size = (
            max(1, round(width * self._scale)),
            max(1, round(height * self._scale))
        )

        if self._background_scaled is None or size != self._background_size:
            self._background_scaled = pygame.transform.smoothscale(
                self._background_image,
                size
            )
            self._background_size = size

        surface.blit(
            self._background_scaled,
            self._world_to_screen((0, 0))
        )

    def _draw_robot(self, surface, robot, config, carrying=False) -> None:
        """Rotate the assembled artwork around the physical robot center"""
        if self._robot_assets is None:
            self._load_robot_assets()

        image_key = (
            config["wheels"],
            config["battery"],
            config["front_sensor"],
            config.get("gripper", False),
            carrying
        )

        if image_key != self._robot_image_key:
            self._robot_image = self._compose_robot(config, carrying)
            self._robot_image_key = image_key

        # Pygame rotation uses the opposite visible sign from our world angles
        angle_degrees = -math.degrees(robot["angle"])
        image = pygame.transform.rotozoom(
            self._robot_image,
            angle_degrees,
            self._scale / ROBOT_ART_SCALE
        )

        rect = image.get_rect(
            center=self._world_to_screen(robot["position"])
        )
        surface.blit(image, rect)

    def _draw_telemetry(self, surface, snapshot) -> None:
        # Pygame initialization belongs to the application
        if not pygame.font.get_init():
            return

        if self._font is None:
            self._font = pygame.font.Font(None, 22)

        robot = snapshot["robot"]
        config = snapshot["config"]
        speed = math.hypot(*robot["velocity"])
        goal_text = "reached" if snapshot["goal_reached"] else "not reached"

        text = (
            f"{config['name']} | Speed: {speed:.1f} | "
            f"Turn: {robot['angular_velocity']:.2f} rad/s"
        )
        components = (
            f"Wheels: {'yes' if config['wheels'] else 'no'} | "
            f"Battery: {'yes' if config['battery'] else 'no'} | "
            f"Sensor: {'yes' if config['front_sensor'] else 'no'} | "
            f"Goal: {goal_text}"
        )

        for index, line in enumerate((text, components)):
            image = self._font.render(line, True, TEXT_COLOR)
            position = (self.rect.left + 8, self.rect.top + 8 + index * 24)
            background = pygame.Rect(position, image.get_size())
            pygame.draw.rect(surface, BACKGROUND_COLOR, background.inflate(6, 4))
            surface.blit(image, position)

    def draw(self, surface: pygame.Surface, engine: PhysicsEngine, *, show_telemetry=True) -> None:
        """Draw current state inside the viewport without advancing physics"""
        if self.rect.width <= 0 or self.rect.height <= 0:
            return

        snapshot = engine.get_snapshot()
        self._update_transform(snapshot["world_size"])

        previous_clip = surface.get_clip()
        surface.set_clip(previous_clip.clip(self.rect))

        try:
            surface.fill(BACKGROUND_COLOR, self.rect)
            has_background = snapshot.get("background") is not None

            if has_background:
                self._draw_map_image(surface, snapshot)

                if snapshot["goal_reached"] and snapshot["goal"] is not None:
                    points = [
                        self._world_to_screen(vertex)
                        for vertex in snapshot["goal"]
                    ]
                    pygame.draw.polygon(
                        surface,
                        GOAL_REACHED_COLOR,
                        points,
                        3
                    )
            else:
                self._draw_background(surface, snapshot["world_size"])

                if snapshot["goal"] is not None:
                    color = (
                        GOAL_REACHED_COLOR
                        if snapshot["goal_reached"]
                        else GOAL_COLOR
                    )
                    self._draw_polygon(surface, color, snapshot["goal"])

                for vertices in snapshot["obstacles"]:
                    self._draw_polygon(surface, OBSTACLE_COLOR, vertices)

                self._draw_walls(surface, snapshot["walls"])

            for crate in snapshot.get("crates", ()):
                name = crate.get("image")

                if name is None:
                    self._draw_polygon(surface, CRATE_COLOR, crate["vertices"])
                    points = [
                        self._world_to_screen(vertex)
                        for vertex in crate["vertices"]
                    ]
                    pygame.draw.polygon(surface, TEXT_COLOR, points, 1)
                    continue

                if name not in self._crate_images:
                    image = pygame.image.load(
                        str(MAPS_DIR / name)
                    ).convert_alpha()
                    bounds = image.get_bounding_rect()
                    self._crate_images[name] = image.subsurface(bounds).copy()

                size = (
                    max(1, round(crate["size"][0] * self._scale)),
                    max(1, round(crate["size"][1] * self._scale))
                )
                key = (name, size)

                if key not in self._scaled_crate_images:
                    self._scaled_crate_images[key] = pygame.transform.smoothscale(
                        self._crate_images[name],
                        size
                    )

                image = pygame.transform.rotate(
                    self._scaled_crate_images[key],
                    -math.degrees(crate["angle"])
                )
                rect = image.get_rect(
                    center=self._world_to_screen(crate["position"])
                )
                surface.blit(image, rect)

            self._draw_robot(
                surface,
                snapshot["robot"],
                snapshot["config"],
                snapshot.get("held_crate_id") is not None
            )
            if show_telemetry:
                self._draw_telemetry(surface, snapshot)
        finally:
            surface.set_clip(previous_clip)