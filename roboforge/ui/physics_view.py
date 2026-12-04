import math
import pygame

from roboforge.core.physics_engine import PhysicsEngine

BACKGROUND_COLOR = (22, 24, 30)
WORLD_COLOR = (30, 34, 42)
GRID_COLOR = (42, 47, 56)
WALL_COLOR = (180, 180, 180)
OBSTACLE_COLOR = (160, 100, 60)
ROBOT_COLOR = (70, 150, 230)
GOAL_COLOR = (40, 100, 60)
GOAL_REACHED_COLOR = (60, 200, 90)
TEXT_COLOR = (235, 235, 235)
CRATE_COLOR = (190, 140, 70)

GRID_SPACING = 50
VIEW_PADDING = 12

class PhysicsView:
    """Draw engine snapshots inside a viewport without advancing physics"""

    def __init__(self, rect: pygame.Rect) -> None:
        self.rect = rect.copy()
        self._scale = 1.0
        self._offset = (0.0, 0.0)
        self._font = None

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

    def _draw_robot(self, surface, robot, config) -> None:
        vertices = robot["vertices"]
        self._draw_polygon(surface, ROBOT_COLOR, vertices)

        points = [self._world_to_screen(vertex) for vertex in vertices]
        pygame.draw.polygon(surface, TEXT_COLOR, points, 1)

        x, y = robot["position"]
        angle = robot["angle"]

        # Calculate the front edge from the snapshot geometry
        edge_lengths = [
            math.dist(vertices[index], vertices[(index + 1) % len(vertices)])
            for index in range(len(vertices))
        ]
        forward_length = max(edge_lengths) / 2
        front = (
            x + forward_length * math.cos(angle),
            y + forward_length * math.sin(angle),
        )

        pygame.draw.line(
            surface,
            TEXT_COLOR,
            self._world_to_screen((x, y)),
            self._world_to_screen(front),
            max(1, round(2 * self._scale)),
        )

        if config["front_sensor"]:
            pygame.draw.circle(
                surface,
                (255, 210, 70),
                self._world_to_screen(front),
                max(2, round(3 * self._scale)),
            )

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

    def draw(self, surface: pygame.Surface, engine: PhysicsEngine) -> None:
        """Draw current state inside the viewport. Return None"""
        if self.rect.width <= 0 or self.rect.height <= 0:
            return

        snapshot = engine.get_snapshot()
        self._update_transform(snapshot["world_size"])

        previous_clip = surface.get_clip()
        surface.set_clip(previous_clip.clip(self.rect))

        try:
            surface.fill(BACKGROUND_COLOR, self.rect)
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

            for crate in snapshot.get("crates", ()):
                self._draw_polygon(surface, CRATE_COLOR, crate["vertices"])

                points = [
                    self._world_to_screen(vertex)
                    for vertex in crate["vertices"]
                ]
                pygame.draw.polygon(surface, TEXT_COLOR, points, 1)

            self._draw_walls(surface, snapshot["walls"])
            self._draw_robot(surface, snapshot["robot"], snapshot["config"])
            self._draw_telemetry(surface, snapshot)
        finally:
            surface.set_clip(previous_clip)