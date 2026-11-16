import pygame

from roboforge.ui import theme


class Panel:

    def __init__(
        self,
        rect: pygame.Rect,
        title: str = "",
        background_color=None,
        border_color=None,
        border_radius=None,
        shadow: bool = True
    ):
        self.rect = rect.copy()
        self.title = title

        if background_color is None:
            self.background_color = theme.PANEL_BACKGROUND
        else:
            self.background_color = background_color

        if border_color is None:
            self.border_color = theme.BORDER_COLOR
        else:
            self.border_color = border_color

        if border_radius is None:
            self.border_radius = theme.PANEL_RADIUS
        else:
            self.border_radius = border_radius

        self.shadow = shadow
        self.shadow_image = None
        self.shadow_settings = None
        self.title_font = pygame.font.Font(str(theme.FONT_TITLE), theme.FONT_MEDIUM)

    def draw(self, surface: pygame.Surface) -> None:

        if self.shadow:
            self._draw_shadow(surface)

        pygame.draw.rect(surface, self.background_color, self.rect, 0, self.border_radius)
        pygame.draw.rect(surface, self.border_color, self.rect, 1, self.border_radius)

        if self.title:
            self._draw_title(surface)

    def _draw_shadow(self, surface: pygame.Surface) -> None:

        margin = theme.SHADOW_BLUR * 3
        width = self.rect.width + 2 * margin
        height = self.rect.height + 2 * margin

        current_settings = (self.rect.size, self.border_radius, theme.SHADOW_BLUR, theme.SHADOW_COLOR)

        if self.shadow_image is None or current_settings != self.shadow_settings:

            shadow_surface = pygame.Surface((width, height), pygame.SRCALPHA)
            shadow_rect = pygame.Rect(margin, margin, self.rect.width, self.rect.height)

            pygame.draw.rect(shadow_surface, theme.SHADOW_COLOR, shadow_rect, 0, self.border_radius)

            self.shadow_image = pygame.transform.gaussian_blur(shadow_surface, theme.SHADOW_BLUR, repeat_edge_pixels=False)
            self.shadow_settings = current_settings

        x = self.rect.x - margin + theme.SHADOW_OFFSET[0]
        y = self.rect.y - margin + theme.SHADOW_OFFSET[1]

        surface.blit(self.shadow_image, (x, y))

    def _draw_title(self, surface: pygame.Surface) -> None:

        title_surface = self.title_font.render(self.title, True, theme.TEXT_ON_BEIGE)
        x = self.rect.x + theme.PADDING
        y = self.rect.y + theme.PADDING

        surface.blit(title_surface, (x, y))
