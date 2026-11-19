import pygame
from roboforge.ui import theme
from roboforge.ui.widgets import Panel, Button, ComponentCard
from roboforge.ui.component_info import COMPONENT_INFO


class BuilderView:
    def __init__(self, rect: pygame.Rect):
        self.rect = rect.copy()
        self.selected_component = "Chassis"

        self.properties_font = pygame.font.Font(str(theme.FONT_BODY_MEDIUM), 18)
        self.properties_small_font = pygame.font.Font(str(theme.FONT_BODY), theme.FONT_SMALL)
        self.popup_font = pygame.font.Font(str(theme.FONT_BODY), 13)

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

        button_x = self.properties_panel.rect.x + 20
        button_y = self.properties_panel.rect.y + 330

        self.install_button = Button(pygame.Rect(button_x, button_y, 105, 42), "Install")
        self.remove_button = Button(pygame.Rect(button_x + 115, button_y, 105, 42), "Remove",
                                    theme.PRIMARY, theme.PRIMARY_HOVER, theme.TEXT_ON_BLUE)

        self.chassis_card = ComponentCard(pygame.Rect(card_x, card_y, 204, 85),
                                          "Chassis", "Robot base frame")
        self.wheels_card = ComponentCard(pygame.Rect(card_x, card_y + 100, 204, 85),
                                         "Wheels", "Movement system")
        self.battery_card = ComponentCard(pygame.Rect(card_x, card_y + 200, 204, 85),
                                          "Battery", "Power supply")
        self.sensor_card = ComponentCard(pygame.Rect(card_x, card_y + 300, 204, 85),
                                         "Front Sensor", "Distance detection")

        self.info_button = Button(pygame.Rect(self.properties_panel.rect.x + 20,
                                              self.properties_panel.rect.y + 245, 220, 42),
                                              "Component Info")

        self.popup_open = False

        self.info_popup = Panel(pygame.Rect(self.rect.centerx - 390, self.rect.centery - 320, 780, 640),
                                "Component Info", None, None, None, True, theme.PRIMARY)
        self.close_popup_button = Button(pygame.Rect(self.info_popup.rect.right - 52,
                                                      self.info_popup.rect.y + 10, 36, 32), "X")

        self.popup_overlay = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        self.popup_overlay.fill((22, 39, 78, 120))

    def handle_event(self, event: pygame.event.Event, config) -> bool:

        if self.popup_open == True:
            if self.close_popup_button.handle_event(event):
                self.popup_open = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.popup_open = False
            return False

        if self.chassis_card.handle_event(event):
            self.selected_component = "Chassis"

        if self.wheels_card.handle_event(event):
            self.selected_component = "Wheels"

        if self.battery_card.handle_event(event):
            self.selected_component = "Battery"

        if self.sensor_card.handle_event(event):
            self.selected_component = "Front Sensor"

        if self.info_button.handle_event(event):
            self.popup_open = True
            return False

        if self.install_button.handle_event(event):
            if self.selected_component == "Wheels":
                if not config.wheels:
                    config.wheels = True
                    return True

            elif self.selected_component == "Battery":
                if not config.battery:
                    config.battery = True
                    return True

            elif self.selected_component == "Front Sensor":
                if not config.front_sensor:
                    config.front_sensor = True
                    return True
        if self.remove_button.handle_event(event):
            if self.selected_component == "Wheels":
                if config.wheels == True:
                    config.wheels = False
                    return True

            elif self.selected_component == "Battery":
                if config.battery == True:
                    config.battery = False
                    return True

            elif self.selected_component == "Front Sensor":
                if config.front_sensor == True:
                    config.front_sensor = False
                    return True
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

        self.install_button.enabled = False
        self.remove_button.enabled = False

        if self.selected_component == "Wheels":
            if config.wheels == False:
                self.install_button.enabled = True
            if config.wheels == True:
                self.remove_button.enabled = True

        if self.selected_component == "Battery":
            if config.battery == False:
                self.install_button.enabled = True
            if config.battery == True:
                self.remove_button.enabled = True

        if self.selected_component == "Front Sensor":
            if config.front_sensor == False:
                self.install_button.enabled = True
            if config.front_sensor == True:
                self.remove_button.enabled = True

        self.install_button.draw(surface)
        self.remove_button.draw(surface)

        self.info_button.draw(surface)

        if self.popup_open:
            self._draw_popup(surface)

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

    def _draw_popup(self, surface: pygame.Surface) -> None:
        surface.blit(self.popup_overlay, self.rect.topleft)

        self.info_popup.draw(surface)
        self.close_popup_button.draw(surface)

        info = COMPONENT_INFO[self.selected_component]

        x = self.info_popup.rect.x + 35
        y = self.info_popup.rect.y + 75

        name_surface = self.properties_font.render(self.selected_component, True, theme.TEXT_ON_BEIGE)
        surface.blit(name_surface, (x, y))

        y += 38

        for section in info:
            title_surface = self.properties_font.render(section, True, theme.PRIMARY)
            surface.blit(title_surface, (x, y))

            y += 27

            for line in info[section]:
                text_surface = self.popup_font.render(line, True, theme.TEXT_ON_BEIGE)
                surface.blit(text_surface, (x, y))
                y += 21

            y += 9
        