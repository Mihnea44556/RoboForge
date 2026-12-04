import pygame

from roboforge.ui import theme
from roboforge.ui.widgets import Popup

class SettingsPopup:
    def __init__(self, screen_rect: pygame.Rect):

        self.text_font = pygame.font.Font(str(theme.FONT_BODY), 17)
        # settings panel
        self.popup = Popup(pygame.Rect(screen_rect.centerx - 280, screen_rect.centery - 125, 560, 250),
                           "Settings", theme.SETTINGS_HEADER, theme.SETTINGS_BACKGROUND)

    def show(self):
        self.popup.show()

    def handle_event(self, event: pygame.event.Event) -> bool:
        return self.popup.handle_event(event)

    def draw(self, surface: pygame.Surface) -> None:
        if self.popup.is_open == True:
            # settings panel
            self.popup.draw(surface)
            # text
            text = self.text_font.render("Robot settings are available in Builder.", True, theme.SETTINGS_TEXT)
            x = self.popup.panel.rect.x + (self.popup.panel.rect.width - text.get_width()) // 2
            surface.blit(text, (x, self.popup.panel.rect.y + 115))