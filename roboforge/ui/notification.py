import pygame

from roboforge.ui import theme
from roboforge.ui.widgets import Panel, Button

class NotificationPopup:
    def __init__(self, screen_rect: pygame.Rect):

        self.is_open = False
        self.message = ""
        self.kind = "error"
        self.text_font = pygame.font.Font(str(theme.FONT_BODY), 16)
        # notif panel
        self.panel = Panel(pygame.Rect(screen_rect.centerx - 320, screen_rect.bottom - 205, 640, 180),
                           "Notification", None, None, None, True, theme.PRIMARY)
        # close button
        self.close_button = Button(pygame.Rect(self.panel.rect.right - 48,
                                               self.panel.rect.y + 10, 32, 32), "X",
                                               theme.PANEL_BACKGROUND, theme.SECONDARY, theme.TEXT_ON_BEIGE)
        # robot image
        self.robot_image = None

    def show(self, title, message, kind="error"):
        self.is_open = True
        self.panel.title = title
        self.message = message
        self.kind = kind
        
        # robot image
        if self.kind == "success":
            self.robot_image = pygame.image.load(str(theme.GRAPHICS_DIR / "robot_waving.png")).convert_alpha()
        elif self.kind == "warning":
            self.robot_image = pygame.image.load(str(theme.GRAPHICS_DIR / "robot_nerdy.png")).convert_alpha()
        elif self.kind == "info":
            self.robot_image = pygame.image.load(str(theme.GRAPHICS_DIR / "robot_reading.png")).convert_alpha()
        else:
            self.robot_image = pygame.image.load(str(theme.GRAPHICS_DIR / "robot_idea.png")).convert_alpha()
        robot_width = self.robot_image.get_width()
        robot_height = self.robot_image.get_height()
        scale = min(95 / robot_width, 95 / robot_height)
        new_width = int(robot_width * scale)
        new_height = int(robot_height * scale)
        self.robot_image = pygame.transform.smoothscale(self.robot_image, (new_width, new_height))

    def handle_event(self, event: pygame.event.Event) -> bool:
        if self.is_open == False:
            return False

        if self.close_button.handle_event(event):
            self.is_open = False
            return True

        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.panel.rect.collidepoint(event.pos):
                return True

        if event.type == pygame.MOUSEBUTTONUP:
            if self.panel.rect.collidepoint(event.pos):
                return True
        return False
    def draw(self, surface: pygame.Surface) -> None:
        if self.is_open == True:
            # color notif
            if self.kind == "warning":
                color = theme.NOTIFICATION_WARNING
            elif self.kind == "error":
                color = theme.NOTIFICATION_ERROR
            elif self.kind == "success":
                color = theme.SUCCESS
            else:
                color = theme.PRIMARY

            # draw panel
            self.panel.header_color = color
            self.panel.draw(surface)

            # robot image
            robot_rect = self.robot_image.get_rect()
            robot_rect.center = (self.panel.rect.x + 75, self.panel.rect.y + 120)
            surface.blit(self.robot_image, robot_rect)
            # text
            lines = self.message.split("\n")
            x = self.panel.rect.x + 145
            y = self.panel.rect.y + 78
            for line in lines:
                text = self.text_font.render(line, True, theme.TEXT_ON_BEIGE)
                surface.blit(text, (x, y))
                y += 26
            # close button
            self.close_button.draw(surface)