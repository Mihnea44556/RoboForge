import pygame
from roboforge.ui import theme
from roboforge.ui.widgets import Panel, Button, ComponentCard, Popup
from roboforge.ui.component_info import COMPONENT_INFO


class BuilderView:
    def __init__(self, rect: pygame.Rect):
        self.rect = rect.copy()
        self.selected_component = "Chassis"

        self.properties_font = pygame.font.Font(str(theme.FONT_BODY_MEDIUM), 18)
        self.properties_small_font = pygame.font.Font(str(theme.FONT_BODY), theme.FONT_SMALL)
        self.popup_font = pygame.font.Font(str(theme.FONT_BODY), 13)
        self.popup_title_font = pygame.font.Font(str(theme.FONT_TITLE), 23)
        self.popup_section_font = pygame.font.Font(str(theme.FONT_TITLE), 16)

        # main panels
        self.components_panel = Panel(pygame.Rect(self.rect.x + 20,
                                      self.rect.y + 24, 290, self.rect.height - 48),
                                      "Components", None, None, None, True, theme.PRIMARY)

        self.properties_panel = Panel(pygame.Rect(self.rect.right - 280,
                                                  self.rect.y + 24, 260, 420),
                                      "Properties", None, None, None, True, theme.PRIMARY)

        self.workspace_panel = Panel(pygame.Rect(self.components_panel.rect.right + 20,
                                                 self.rect.y + 24,
                                                 self.properties_panel.rect.left -
                                                 self.components_panel.rect.right - 40,
                                                 self.rect.height - 148),
                                     "Robot Workspace", None, None, None, True, theme.PRIMARY)
        self.motor_panel = Panel(pygame.Rect(self.properties_panel.rect.x,
                                             self.properties_panel.rect.bottom + 20,
                                             self.properties_panel.rect.width, 240),
                                 "Motor Settings", None, None, None, True, theme.PRIMARY)

        card_x = self.components_panel.rect.x + 18
        card_y = self.components_panel.rect.y + 80

        button_x = self.properties_panel.rect.x + 20
        button_y = self.properties_panel.rect.y + 330

        self.install_button = Button(pygame.Rect(button_x, button_y, 105, 42), "Install")
        self.remove_button = Button(pygame.Rect(button_x + 115, button_y, 105, 42), "Remove",
                                    theme.PRIMARY, theme.PRIMARY_HOVER, theme.TEXT_ON_BLUE)

        self.chassis_card = ComponentCard(pygame.Rect(card_x, card_y, 254, 100),
                                          "Chassis", "Robot base frame")
        self.wheels_card = ComponentCard(pygame.Rect(card_x, card_y + 115, 254, 100),
                                         "Wheels", "Movement system")
        self.battery_card = ComponentCard(pygame.Rect(card_x, card_y + 230, 254, 100),
                                          "Battery", "Power supply")
        self.sensor_card = ComponentCard(pygame.Rect(card_x, card_y + 345, 254, 100),
                                         "Front Sensor", "Distance detection")
        self.gripper_card = ComponentCard(pygame.Rect(card_x, card_y + 460, 254, 100),
                                          "Gripper", "Object handling")

        self.info_button = Button(pygame.Rect(self.properties_panel.rect.x + 20,
                                              self.properties_panel.rect.y + 245, 220, 42),
                                              "Component Info")

        # component info
        self.popup = Popup(pygame.Rect(self.rect.centerx - 420, self.rect.centery - 310, 840, 620),
                           "Component Info")

        self.chassis_image = pygame.image.load(str(theme.GRAPHICS_DIR / "chassis.png")).convert_alpha()
        self.wheel_image = pygame.image.load(str(theme.GRAPHICS_DIR / "wheel_side_view.png")).convert_alpha()
        self.wheel_image = pygame.transform.rotozoom(self.wheel_image, -4, 0.145)
        self.right_wheel_image = pygame.transform.flip(self.wheel_image, True, False)
        self.battery_image = pygame.image.load(str(theme.GRAPHICS_DIR / "battery.png")).convert_alpha()
        self.sensor_image = pygame.image.load(str(theme.GRAPHICS_DIR / "front_sensor.png")).convert_alpha()
        self.gripper_image = pygame.image.load(str(theme.GRAPHICS_DIR / "gripper_open.png")).convert_alpha()
        self.chassis_image = pygame.transform.smoothscale(self.chassis_image, (270, 200))
        self.battery_image = pygame.transform.smoothscale(self.battery_image, (115, 85))
        self.sensor_image = pygame.transform.smoothscale(self.sensor_image, (100, 60))
        self.gripper_image = pygame.transform.smoothscale(self.gripper_image, (180, 120))
        self.gripper_image = pygame.transform.rotate(self.gripper_image, 90)

        self.motor_slider_rect = pygame.Rect(self.motor_panel.rect.x + 20,
                                             self.motor_panel.rect.y + 140, 220, 10)
        self.motor_is_modified = False

        self.dragged_component = None
        self.drag_start_pos = (0, 0)
        self.drag_active = False

        # small images for components on the left
        self.chassis_small = pygame.transform.smoothscale(self.chassis_image, (42, 32))
        self.wheel_front_image = pygame.image.load(str(theme.GRAPHICS_DIR / "wheel.png")).convert_alpha()
        self.wheel_front_image = pygame.transform.smoothscale(self.wheel_front_image, (42, 42))
        self.battery_small = pygame.transform.smoothscale(self.battery_image, (42, 32))
        self.sensor_small = pygame.transform.smoothscale(self.sensor_image, (42, 26))
        self.gripper_small = pygame.transform.smoothscale(self.gripper_image, (30, 44))
        self.info_icon = pygame.image.load(str(theme.GRAPHICS_DIR / "info_symbol.png")).convert_alpha()
        self.info_icon = pygame.transform.smoothscale(self.info_icon, (27, 27))
        self.tip_icon = pygame.image.load(str(theme.GRAPHICS_DIR / "builder.png")).convert_alpha()
        self.tip_icon = pygame.transform.smoothscale(self.tip_icon, (38, 38))
        self.idea_icon = pygame.image.load(str(theme.GRAPHICS_DIR / "robot_idea.png")).convert_alpha()
        self.idea_icon = pygame.transform.smoothscale(self.idea_icon, (28, 28))
        self.chassis_card.image = self.chassis_small
        self.wheels_card.image = self.wheel_front_image
        self.battery_card.image = self.battery_small
        self.sensor_card.image = self.sensor_small
        self.gripper_card.image = self.gripper_small

    def handle_event(self, event: pygame.event.Event, config) -> bool:

        if self.popup.is_open == True:
            self.popup.handle_event(event)
            return False

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if self.motor_slider_rect.inflate(0, 24).collidepoint(event.pos):
                    self.motor_is_modified = True
                    return self._change_motor_power(event.pos[0], config)

        if event.type == pygame.MOUSEMOTION:
            if self.motor_is_modified == True:
                return self._change_motor_power(event.pos[0], config)

        if event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                if self.motor_is_modified == True:
                    self.motor_is_modified = False
                    return self._change_motor_power(event.pos[0], config)

        if self.chassis_card.handle_event(event):
            self.selected_component = "Chassis"

        if self.wheels_card.handle_event(event):
            self.selected_component = "Wheels"

        if self.battery_card.handle_event(event):
            self.selected_component = "Battery"

        if self.sensor_card.handle_event(event):
            self.selected_component = "Front Sensor"

        if self.gripper_card.handle_event(event):
            self.selected_component = "Gripper"

        if self.info_button.handle_event(event):
            self.popup.show()
            return False

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if self.wheels_card.rect.collidepoint(event.pos):
                    self.dragged_component = "Wheels"
                    self.drag_start_pos = event.pos

                elif self.battery_card.rect.collidepoint(event.pos):
                    self.dragged_component = "Battery"
                    self.drag_start_pos = event.pos

                elif self.sensor_card.rect.collidepoint(event.pos):
                    self.dragged_component = "Front Sensor"
                    self.drag_start_pos = event.pos

                elif self.gripper_card.rect.collidepoint(event.pos):
                    self.dragged_component = "Gripper"
                    self.drag_start_pos = event.pos

        if event.type == pygame.MOUSEMOTION:
            if self.dragged_component != None:
                # checking if the drag is beggining or not. chose 8 as limit for drag beggining
                if abs(event.pos[0] - self.drag_start_pos[0]) > 8:
                    self.drag_active = True

                if abs(event.pos[1] - self.drag_start_pos[1]) > 8:
                    self.drag_active = True

        # installing component when mouse no longer active
        if event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                if self.dragged_component != None:
                    if self.drag_active == True:
                        component = self.dragged_component
                        self.dragged_component = None
                        self.drag_active = False
                        if self.workspace_panel.rect.collidepoint(event.pos):
                            if component == "Wheels":
                                if config.wheels == False:
                                    config.wheels = True
                                    return True

                            elif component == "Battery":
                                if config.battery == False:
                                    config.battery = True
                                    return True

                            elif component == "Front Sensor":
                                if config.front_sensor == False:
                                    config.front_sensor = True
                                    return True

                            elif component == "Gripper":
                                if getattr(config, "gripper", False) == False:
                                    config.gripper = True
                                    return True
                        return False
                    self.dragged_component = None
                    self.drag_active = False

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                chassis_rect, left_wheel_rect, right_wheel_rect, battery_rect, sensor_rect, gripper_rect = self._get_robot_rects()

                if getattr(config, "gripper", False) == True:
                    if gripper_rect.collidepoint(event.pos):
                        self.selected_component = "Gripper"
                        return False

                if config.front_sensor == True:
                    if sensor_rect.collidepoint(event.pos):
                        self.selected_component = "Front Sensor"
                        return False

                if config.battery == True:
                    if battery_rect.collidepoint(event.pos):
                        self.selected_component = "Battery"
                        return False

                if config.wheels == True:
                    if left_wheel_rect.collidepoint(event.pos) or right_wheel_rect.collidepoint(event.pos):
                        self.selected_component = "Wheels"
                        return False

                if chassis_rect.collidepoint(event.pos):
                    self.selected_component = "Chassis"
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

            elif self.selected_component == "Gripper":
                if not getattr(config, "gripper", False):
                    config.gripper = True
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

            elif self.selected_component == "Gripper":
                if getattr(config, "gripper", False) == True:
                    config.gripper = False
                    return True
        return False

    def draw(self, surface: pygame.Surface, config) -> None:

        self.components_panel.draw(surface)
        self.workspace_panel.draw(surface)
        self.properties_panel.draw(surface)
        self.motor_panel.draw(surface)
        self.chassis_card.draw(surface, True,
                               self.selected_component == "Chassis")
        self.wheels_card.draw(surface, config.wheels,
                              self.selected_component == "Wheels")
        self.battery_card.draw(surface, config.battery,
                               self.selected_component == "Battery")
        self.sensor_card.draw(surface, config.front_sensor,
                              self.selected_component == "Front Sensor")
        self.gripper_card.draw(surface, getattr(config, "gripper", False),
                               self.selected_component == "Gripper")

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

        if self.selected_component == "Gripper":
            if getattr(config, "gripper", False) == False:
                self.install_button.enabled = True
            if getattr(config, "gripper", False) == True:
                self.remove_button.enabled = True

        self.install_button.draw(surface)
        self.remove_button.draw(surface)

        self.info_button.draw(surface)
        surface.blit(self.info_icon, (self.info_button.rect.x + 12,
                                      self.info_button.rect.centery - 13))
        self._draw_motor_power(surface, config)
        self._draw_robot(surface, config)
        self._draw_workspace_tip(surface)

        # draw component while dragging
        if self.drag_active == True:
            if self.dragged_component == "Wheels":
                image = self.wheel_image
            elif self.dragged_component == "Battery":
                image = self.battery_image
            elif self.dragged_component == "Front Sensor":
                image = self.sensor_image
            elif self.dragged_component == "Gripper":
                image = self.gripper_image
            image_rect = image.get_rect()
            image_rect.center = pygame.mouse.get_pos()
            surface.blit(image, image_rect)

        if self.popup.is_open == True:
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

        elif self.selected_component == "Front Sensor":
            description = "Distance detection"
            installed = config.front_sensor

        else:
            description = "Object handling"
            installed = getattr(config, "gripper", False)

        x = self.properties_panel.rect.x + 20
        y = self.properties_panel.rect.y + 85

        if self.selected_component == "Chassis":
            component_icon = self.chassis_small
        elif self.selected_component == "Wheels":
            component_icon = self.wheel_front_image
        elif self.selected_component == "Battery":
            component_icon = self.battery_small
        elif self.selected_component == "Front Sensor":
            component_icon = self.sensor_small
        else:
            component_icon = self.gripper_small
        surface.blit(component_icon, component_icon.get_rect(center=(x + 22, y + 17)))

        name_surface = self.properties_font.render(self.selected_component, True, theme.TEXT_ON_BEIGE)
        surface.blit(name_surface, (x + 58, y))

        description_surface = self.properties_small_font.render(description, True, theme.TEXT_ON_BEIGE)
        surface.blit(description_surface, (x, y + 40))

        if installed:
            status_text ="INSTALLED"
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

    def _wrap_popup_text(self, text, width):
        words = text.split()
        lines = []
        current_line = ""
        for word in words:
            next_line = current_line + " " + word if current_line else word
            if self.popup_font.size(next_line)[0] > width and current_line:
                lines.append(current_line)
                current_line = word
            else:
                current_line = next_line
        if current_line:
            lines.append(current_line)
        return lines

    def _draw_popup(self, surface: pygame.Surface) -> None:
        self.popup.draw(surface)
        info = COMPONENT_INFO[self.selected_component]

        if self.selected_component == "Chassis":
            component_icon = self.chassis_small
            description = self.chassis_card.description
        elif self.selected_component == "Wheels":
            component_icon = self.wheel_front_image
            description = self.wheels_card.description
        elif self.selected_component == "Battery":
            component_icon = self.battery_small
            description = self.battery_card.description
        elif self.selected_component == "Front Sensor":
            component_icon = self.sensor_small
            description = self.sensor_card.description
        else:
            component_icon = self.gripper_small
            description = self.gripper_card.description

        popup_rect = self.popup.panel.rect
        header_rect = pygame.Rect(popup_rect.x + 24, popup_rect.y + 69,
                                  popup_rect.width - 48, 101)
        pygame.draw.rect(surface, theme.BACKGROUND, header_rect, 0, 10)
        pygame.draw.rect(surface, theme.SECONDARY, header_rect, 2, 10)

        scale = min(70 / component_icon.get_width(), 70 / component_icon.get_height())
        icon = pygame.transform.smoothscale(component_icon,
                                           (int(component_icon.get_width() * scale),
                                            int(component_icon.get_height() * scale)))
        surface.blit(icon, icon.get_rect(center=(header_rect.x + 62, header_rect.centery)))
        name_surface = self.popup_title_font.render(self.selected_component, True, theme.PRIMARY)
        surface.blit(name_surface, (header_rect.x + 126, header_rect.y + 21))
        description_surface = self.properties_small_font.render(description, True, theme.TEXT_ON_BEIGE)
        surface.blit(description_surface, (header_rect.x + 128, header_rect.y + 61))
        surface.blit(self.info_icon, (header_rect.right - 45, header_rect.y + 18))

        for index, section in enumerate(info):
            x = popup_rect.x + 35 + index % 2 * 405
            y = popup_rect.y + 197 + index // 2 * 198
            title_surface = self.popup_section_font.render(section, True, theme.PRIMARY)
            surface.blit(title_surface, (x, y))
            text_y = y + 42
            for line in info[section]:
                for wrapped_line in self._wrap_popup_text(line, 350):
                    text_surface = self.popup_font.render(wrapped_line, True, theme.TEXT_ON_BEIGE)
                    surface.blit(text_surface, (x, text_y))
                    text_y += 16
                text_y += 4

    def _draw_workspace_tip(self, surface: pygame.Surface) -> None:
        tip_rect = pygame.Rect(self.workspace_panel.rect.x,
                               self.workspace_panel.rect.bottom + 16,
                               self.workspace_panel.rect.width,
                               self.components_panel.rect.bottom - self.workspace_panel.rect.bottom - 16)
        pygame.draw.rect(surface, theme.PANEL_BACKGROUND, tip_rect, 0, 10)
        pygame.draw.rect(surface, theme.BORDER_COLOR, tip_rect, 1, 10)
        surface.blit(self.tip_icon, (tip_rect.x + 20, tip_rect.y + 23))
        title_surface = self.popup_section_font.render("Quick Tip", True, theme.PRIMARY)
        surface.blit(title_surface, (tip_rect.x + 74, tip_rect.y + 15))
        text_surface = self.properties_small_font.render("Drag parts here, or select a card and press Install.",
                                                         True, theme.TEXT_ON_BEIGE)
        surface.blit(text_surface, (tip_rect.x + 74, tip_rect.y + 45))

    def _draw_robot(self, surface: pygame.Surface, config) -> None:

        chassis_rect, left_wheel_rect, right_wheel_rect, battery_rect, sensor_rect, gripper_rect = self._get_robot_rects()
        surface.blit(self.chassis_image, chassis_rect)
        if config.wheels == True:
            surface.blit(self.wheel_image, left_wheel_rect)
            surface.blit(self.right_wheel_image, right_wheel_rect)

        if config.battery == True:
            surface.blit(self.battery_image, battery_rect)

        if config.front_sensor == True:
            surface.blit(self.sensor_image, sensor_rect)

        if getattr(config, "gripper", False) == True:
            surface.blit(self.gripper_image, gripper_rect)

    def _change_motor_power(self, mouse_x, config) -> bool:
        position = mouse_x - self.motor_slider_rect.x
        if position < 0:
            position = 0
        if position > self.motor_slider_rect.width:
            position = self.motor_slider_rect.width

        new_power = round(0.5 + position / self.motor_slider_rect.width, 1)
        if new_power != config.motor_power:
            config.motor_power = new_power
            return True

        return False

    def _draw_motor_power(self, surface: pygame.Surface, config) -> None:

        #info on what you can adjust
        text = self.properties_small_font.render("Adjust motor strength", True, theme.TEXT_ON_BEIGE)
        surface.blit(text, (self.motor_panel.rect.x + 20, self.motor_panel.rect.y + 70))

        #slider title
        text = self.properties_font.render("Motor Power", True, theme.TEXT_ON_BEIGE)
        surface.blit(text, (self.motor_slider_rect.x, self.motor_slider_rect.y - 45))
        text = self.properties_small_font.render(str(round(config.motor_power, 1)) + "x",
                                                 True, theme.PRIMARY)
        surface.blit(text, (self.motor_slider_rect.x + 175, self.motor_slider_rect.y - 42))

        pygame.draw.rect(surface, theme.BORDER_COLOR, self.motor_slider_rect, 0, 5)

        x = self.motor_slider_rect.x + int((config.motor_power - 0.5) *
                                           self.motor_slider_rect.width)
        blue_bar = pygame.Rect(self.motor_slider_rect.x, self.motor_slider_rect.y,
                               x - self.motor_slider_rect.x, 10)
        pygame.draw.rect(surface, theme.PRIMARY, blue_bar, 0, 5)
        pygame.draw.circle(surface, theme.SECONDARY,
                           (x, self.motor_slider_rect.centery), 11)
        pygame.draw.circle(surface, theme.PRIMARY,
                           (x, self.motor_slider_rect.centery), 11, 2)
        text = self.properties_small_font.render("0.5", True, theme.TEXT_ON_BEIGE)
        surface.blit(text, (self.motor_slider_rect.x, self.motor_slider_rect.y + 25))
        text = self.properties_small_font.render("1.5", True, theme.TEXT_ON_BEIGE)
        surface.blit(text, (self.motor_slider_rect.right - 30, self.motor_slider_rect.y + 25))

    def _get_robot_rects(self):
        chassis_rect = self.chassis_image.get_rect()
        chassis_rect.x = self.workspace_panel.rect.centerx - chassis_rect.width // 2
        chassis_rect.y = self.workspace_panel.rect.centery + 70 - chassis_rect.height // 2

        left_wheel_rect = self.wheel_image.get_rect()
        left_wheel_rect.x = chassis_rect.left + 18 - left_wheel_rect.width // 2
        left_wheel_rect.y = chassis_rect.centery - left_wheel_rect.height // 2

        right_wheel_rect = self.right_wheel_image.get_rect()
        right_wheel_rect.x = chassis_rect.right - 18 - right_wheel_rect.width // 2
        right_wheel_rect.y = chassis_rect.centery - right_wheel_rect.height // 2

        battery_rect = self.battery_image.get_rect()
        battery_rect.x = chassis_rect.x + chassis_rect.width // 2 - battery_rect.width // 2
        battery_rect.y = chassis_rect.y + chassis_rect.height // 2 + 15 - battery_rect.height // 2

        sensor_rect = self.sensor_image.get_rect()
        sensor_rect.x = chassis_rect.x + chassis_rect.width // 2 - sensor_rect.width // 2
        sensor_rect.y = chassis_rect.y + 20 - sensor_rect.height // 2

        gripper_rect = self.gripper_image.get_rect()
        gripper_rect.centerx = chassis_rect.centerx
        gripper_rect.bottom = sensor_rect.top + 10

        return chassis_rect, left_wheel_rect, right_wheel_rect, battery_rect, sensor_rect, gripper_rect