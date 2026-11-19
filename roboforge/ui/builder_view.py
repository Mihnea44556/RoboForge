import pygame
from roboforge.ui import theme
from roboforge.ui.widgets import Panel, Button, ComponentCard


class BuilderView:
    def __init__(self, rect: pygame.Rect):
        self.rect = rect.copy()
        self.selected_component = "Chassis"

        self.properties_font = pygame.font.Font(str(theme.FONT_BODY_MEDIUM), 18)
        self.properties_small_font = pygame.font.Font(str(theme.FONT_BODY), theme.FONT_SMALL)

        self.components_panel = Panel(pygame.Rect(self.rect.x + 20,
                                      self.rect.y + 80, 240, self.rect.height - 120),
                                      "Components", None, None, None, True, theme.PRIMARY)
        self.properties_panel = Panel(pygame.Rect(self.rect.right - 280, self.rect.y + 80,
                                                  260, self.rect.height - 120),
                                      "Properties", None, None, None, True, theme.PRIMARY)
        self.workspace_panel = Panel(pygame.Rect(self.components_panel.rect.right + 20,self.rect.y + 80,
                                                 self.properties_panel.rect.left -
                                                 self.components_panel.rect.right - 40,
                                                 rect.height - 120),
                                     "Robot Workspace", None, None, None, True, theme.PRIMARY)

        card_x = self.components_panel.rect.x + 18
        card_y = self.components_panel.rect.y + 80

        self.chassis_card = ComponentCard(pygame.Rect(card_x, card_y, 204, 85),
                                          "Chassis", "Robot base frame")
        self.wheels_card = ComponentCard(pygame.Rect(card_x, card_y + 100, 204, 85),
                                         "Wheels", "Movement system")
        self.battery_card = ComponentCard(pygame.Rect(card_x, card_y + 200, 204, 85),
                                          "Battery", "Power supply")
        self.sensor_card = ComponentCard(pygame.Rect(card_x, card_y + 300, 204, 85),
                                         "Front Sensor", "Distance detection")

    def handle_event(self, event: pygame.event.Event, config) -> bool:

        if self.chassis_card.handle_event(event):
            self.selected_component = "Chassis"

        if self.wheels_card.handle_event(event):
            self.selected_component = "Wheels"

        if self.battery_card.handle_event(event):
            self.selected_component = "Battery"

        if self.sensor_card.handle_event(event):
            self.selected_component = "Front Sensor"

        return False

    def draw(self, surface: pygame.Surface, config) -> None:

        self.components_panel.draw(surface)
        self.workspace_panel.draw(surface)
        self.properties_panel.draw(surface)

        self.chassis_card.draw(surface, True,
                               self.selected_component == "Chassis")
        self.wheels_card.draw(surface, config.wheels,
                              self.selected_component == "Wheels")
        self.battery_card.draw(surface, config.battery,
                               self.selected_component == "Battery")
        self.sensor_card.draw(surface, config.front_sensor,
                              self.selected_component == "Front Sensor")

        self._draw_properties(surface, config)

    def _draw_properties(self, surface: pygame.Surface, config) -> None:
        if self.selected_component == "Chassis":
            description = "Robot base frame"
            installed = True

        elif self.selected_component == "Wheels":
            description = "Movement system"
            installed = config.wheels

        elif self.selected_component == "Battery":
            description = "Power supply"
            installed = config.battery

        else:
            description = "Distance detection"
            installed = config.front_sensor

        x = self.properties_panel.rect.x + 20
        y = self.properties_panel.rect.y + 85

        name_surface = self.properties_font.render(self.selected_component, True, theme.TEXT_ON_BEIGE)
        surface.blit(name_surface, (x, y))

        description_surface = self.properties_small_font.render(description, True, theme.TEXT_ON_BEIGE)
        surface.blit(description_surface, (x, y + 40))

        if installed:
            status_text = "INSTALLED"
            status_color = theme.SUCCESS
        else:
            status_text = "AVAILABLE"
            status_color = theme.PRIMARY

        status_rect = pygame.Rect(x, y + 85, 112, 24)
        pygame.draw.rect(surface, status_color, status_rect, 0, 8)

        status_surface = self.properties_small_font.render(status_text, True, theme.TEXT_ON_BLUE)
        text_rect = status_surface.get_rect()
        text_rect.center = status_rect.center
        surface.blit(status_surface, text_rect)
        