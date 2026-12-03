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
        shadow: bool = True,
        header_color = None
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
        self.header_color = header_color

    def draw(self, surface: pygame.Surface) -> None:

        if self.shadow:
            self._draw_shadow(surface)

        pygame.draw.rect(surface, self.background_color, self.rect, 0, self.border_radius)
        if self.header_color is not None:
            self._draw_header(surface)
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

    def _draw_header(self, surface: pygame.Surface) -> None:
        header_rect = pygame.Rect(self.rect.x, self.rect.y, self.rect.width, theme.PANEL_HEADER_HEIGHT)
        pygame.draw.rect(surface, self.header_color, header_rect, 0, self.border_radius, self.border_radius, self.border_radius, 0, 0)

    def _draw_title(self, surface: pygame.Surface) -> None:
        if self.header_color is not None:
            color = theme.TEXT_ON_BLUE
        else:
            color = theme.TEXT_ON_BEIGE

        title_surface = self.title_font.render(self.title, True, color)
        x = self.rect.x + theme.PADDING

        if self.header_color is not None:
            y = self.rect.y + (theme.PANEL_HEADER_HEIGHT - title_surface.get_height()) // 2
        else:
            y = self.rect.y + theme.PADDING

        surface.blit(title_surface, (x, y))

class Button:
    def __init__(
        self,
        rect: pygame.Rect,
        text: str,
        color=None,
        hover_color=None,
        text_color=None,
        enabled: bool = True
    ):
        self.rect = rect.copy()
        if color is None:
            self.color = theme.SECONDARY
        else:
            self.color = color

        if text_color is None:
            self.text_color = theme.TEXT_ON_BEIGE
        else:
            self.text_color = text_color
        
        if hover_color is None:
            self.hover_color = theme.SECONDARY_HOVER
        else:
            self.hover_color = hover_color
        self.enabled = enabled
        self.text = text
        self.is_hovered = False
        self.is_pressed = False

        self.hover_amount = 0.0
        self.last_animation_time = pygame.time.get_ticks()

        self.font = pygame.font.Font(str(theme.FONT_BODY_MEDIUM), theme.FONT_SMALL)

    def handle_event(self, event: pygame.event.Event) -> bool:

        if not self.enabled:
            self.is_hovered = False
            self.is_pressed = False
            return False

        if event.type == pygame.MOUSEMOTION:
            if self.rect.collidepoint(event.pos):
                self.is_hovered = True
            else:
                self.is_hovered = False

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if self.rect.collidepoint(event.pos) == True:
                    self.is_pressed = True

        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                if self.is_pressed and self.rect.collidepoint(event.pos):
                    self.is_pressed = False
                    return True
                self.is_pressed = False
        return False

    def draw(self, surface: pygame.Surface) -> None:

        self._update_animation()
        normal_color = pygame.Color(self.color)
        hover_color = pygame.Color(self.hover_color)

        button_color = normal_color.lerp(hover_color, self.hover_amount)

        if not self.enabled:
            button_color = theme.BUTTON_COLOR

        button_rect = self.rect.copy()

        if self.is_pressed:
            button_rect.y += 2
            button_color = self.hover_color

        pygame.draw.rect(surface, button_color, button_rect, 0, theme.BUTTON_RADIUS)
        self._draw_text(surface)

    def _update_animation(self) -> None:

        current_time = pygame.time.get_ticks()
        time_diff = current_time - self.last_animation_time
        self.last_animation_time = current_time

        change = time_diff / 180

        if not (self.is_hovered and self.enabled):
            self.hover_amount -= change
        else:
            self.hover_amount += change

        if self.hover_amount > 1:
            self.hover_amount = 1
        if self.hover_amount < 0:
            self.hover_amount = 0

    def _draw_text(self, surface: pygame.Surface) -> None:

        text_surface = self.font.render(self.text, True, self.text_color)
        text_rect = text_surface.get_rect()
        button_rect = self.rect.copy()

        if self.is_pressed:
            button_rect.y += 2

        text_rect.center = button_rect.center
        surface.blit(text_surface, text_rect)

class ComponentCard:
    def __init__(self, rect: pygame.Rect, name: str, description: str):
        self.rect = rect.copy()
        self.name = name
        self.description = description

        self.title_font = pygame.font.Font(str(theme.FONT_TITLE), theme.FONT_SMALL)
        self.title_font.set_bold(True)
        self.description_font = pygame.font.Font(str(theme.FONT_BODY), theme.FONT_SMALL)
                                                 
        self.is_hovered = False
        self.image = None

    def draw(self, surface: pygame.Surface, installed: bool, selected: bool = False) -> None:

        if installed:
            status_text = "INSTALLED"
            status_color = theme.SUCCESS
        else:
            status_text = "AVAILABLE"
            status_color = theme.PRIMARY

        if selected:
            border_color = theme.PRIMARY
        elif self.is_hovered:
            border_color = theme.SECONDARY_HOVER
        else:
            border_color = theme.BORDER_COLOR

        pygame.draw.rect(surface, theme.BACKGROUND, self.rect, 0, theme.PANEL_RADIUS)
        pygame.draw.rect(surface, border_color, self.rect, 2, theme.PANEL_RADIUS)

        # image
        if self.image != None:
            image_rect = self.image.get_rect()
            image_rect.center = (self.rect.x + 38, self.rect.y + 50)
            surface.blit(self.image, image_rect)

        # name
        name_surface = self.title_font.render(self.name, True, theme.TEXT_ON_BEIGE)
        x = self.rect.x + 80
        y = self.rect.y + 12
        surface.blit(name_surface, (x, y))

        # description
        description_surface = self.description_font.render(self.description, True, theme.TEXT_ON_BEIGE)
        x = self.rect.x + 80
        y = self.rect.y + 36
        surface.blit(description_surface, (x, y))

        # status
        status_rect = pygame.Rect(self.rect.x + 80, self.rect.y + 68, 112, 22)
        pygame.draw.rect(surface, status_color, status_rect, 0, 8)
        status_surface = self.description_font.render(status_text, True, theme.TEXT_ON_BLUE)
        text_rect = status_surface.get_rect()
        text_rect.center = status_rect.center

        surface.blit(status_surface, text_rect)

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEMOTION:
            if self.rect.collidepoint(event.pos):
                self.is_hovered = True
            else:
                self.is_hovered = False

        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if self.rect.collidepoint(event.pos):
                    return True
        return False
    
class Popup:
    def __init__(self, rect: pygame.Rect, title, header_color=theme.PRIMARY, background_color=theme.PANEL_BACKGROUND):
        self.is_open = False
        # popup panel
        self.panel = Panel(rect, title, background_color, None, None, True, header_color)
        # close button
        self.close_button = Button(pygame.Rect(self.panel.rect.right - 48, self.panel.rect.y + 10, 32, 32), "X",
                                   theme.PANEL_BACKGROUND, theme.SECONDARY, theme.TEXT_ON_BEIGE)

    def show(self):
        self.is_open = True

    def handle_event(self, event: pygame.event.Event) -> bool:
        if self.is_open == False:
            return False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.is_open = False
                return True
        if self.close_button.handle_event(event):
            self.is_open = False
            return True
        return True

    def draw(self, surface: pygame.Surface) -> None:
        if self.is_open == True:
            # background
            overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
            overlay.fill(theme.TEXT_ON_BEIGE + (90,))
            surface.blit(overlay, (0, 0))
            # popup panel
            self.panel.draw(surface)
            # close button
            self.close_button.draw(surface)