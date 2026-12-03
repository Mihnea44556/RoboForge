import pygame

from roboforge.core.physics_engine import ROBOT_SIZE, WORLD_SIZE
from roboforge.ui import theme


class PhysicsView:
    def __init__(self, rect):
        self.rect = rect.copy()
        self.world = pygame.Surface(WORLD_SIZE)

    def draw(self, surface, engine):
        snapshot = engine.get_snapshot()
        self.world.fill(theme.PANEL_BACKGROUND)
        pygame.draw.rect(self.world, (210, 235, 196), snapshot["goal"], border_radius=8)
        pygame.draw.rect(self.world, theme.SUCCESS, snapshot["goal"], width=2, border_radius=8)
        for start, end in snapshot["segments"]:
            pygame.draw.line(self.world, theme.PRIMARY, start, end, 10)
        self._draw_body(snapshot["crate"], (40, 40), (171, 109, 66))
        self._draw_body(snapshot["robot"], ROBOT_SIZE, theme.PRIMARY, nose=True)

        scale = min(self.rect.width / WORLD_SIZE[0], self.rect.height / WORLD_SIZE[1])
        size = tuple(round(dimension * scale) for dimension in WORLD_SIZE)
        image = pygame.transform.smoothscale(self.world, size)
        surface.blit(image, image.get_rect(center=self.rect.center))

    def _draw_body(self, pose, size, color, *, nose=False):
        position, angle = pose
        image = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.rect(image, color, image.get_rect(), border_radius=5)
        if nose:
            pygame.draw.circle(image, theme.SECONDARY, (image.get_width() - 9, image.get_height() // 2), 5)
        rotated = pygame.transform.rotate(image, -angle)
        self.world.blit(rotated, rotated.get_rect(center=position))
