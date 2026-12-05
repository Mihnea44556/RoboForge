from math import degrees, hypot

import pygame

from roboforge.ui import theme
from roboforge.ui.widgets import Button, Panel


class SimulationView:
    def __init__(self, rect):

        self.rect = rect.copy()
        x = self.rect.x + 20
        y = self.rect.y + 24

        # main panels
        self.maps_panel = Panel(pygame.Rect(x, y, 300, 246),"Choose a Map",
            None, None, None, True, theme.PRIMARY)
        self.mode_panel = Panel(pygame.Rect(x, self.maps_panel.rect.bottom + 12, 300, 150),"Control Mode",
            None, None, None, True, theme.PRIMARY)
        self.data_panel = Panel(pygame.Rect(x, self.mode_panel.rect.bottom + 12, 300, 260), "Simulation Data",
            None, None, None, True, theme.PRIMARY)
        self.world_panel = Panel(pygame.Rect(x + 320, y, 900, 632), "Simulation World",
                                 None, None, None, True, theme.PRIMARY)
        self.world_rect = pygame.Rect(self.world_panel.rect.x,
                                      self.world_panel.rect.y + theme.PANEL_HEADER_HEIGHT, 900, 580)

        self.font = pygame.font.Font(str(theme.FONT_TITLE), 17)
        self.small_font = pygame.font.Font(str(theme.FONT_TITLE), 13)
        self.data_font = pygame.font.Font(str(theme.FONT_TITLE), 14)
        self.mode_font = pygame.font.Font(str(theme.FONT_TITLE), 12)

        # map selection
        self.map_ids = ["garden", "city", "tech_lab"]
        self.map_names = ["Garden", "City", "Tech Lab"]
        self.map_files = ["garden_map.png", "city_map.png", "tech_lab_map.png"]
        self.selected_map = "garden"
        self.cards = []
        self.thumbnails = {}
        maps_dir = theme.GRAPHICS_DIR.parent / "maps"
        for i in range(len(self.map_ids)):
            card = pygame.Rect(self.maps_panel.rect.x + 16,
                               self.maps_panel.rect.y + 60 + i * 59, 268, 52)
            self.cards.append(card)
            filename = self.map_files[i]
            if filename is not None:
                image = pygame.image.load(str(maps_dir / filename)).convert_alpha()
                scale = min(94 / image.get_width(), 44 / image.get_height())
                size = tuple(round(dimension * scale) for dimension in image.get_size())
                self.thumbnails[self.map_ids[i]] = pygame.transform.smoothscale(image, size)

        # control mode
        self.control_mode = "Programming"
        self.mode_buttons = {
            "Programming": Button(pygame.Rect(self.mode_panel.rect.x + 14,
                                                 self.mode_panel.rect.y + 63, 156, 49), ""),
            "Keyboard": Button(pygame.Rect(self.mode_panel.rect.x + 180,
                                              self.mode_panel.rect.y + 63, 106, 49), ""),
        }

        # simulation controls
        self.buttons = {}
        names = ["Run", "Pause", "Reset", "Step"]
        for i in range(len(names)):
            color = theme.PRIMARY
            hover = theme.PRIMARY_HOVER
            if names[i] == "Run":
                color = theme.SUCCESS
                hover = theme.SUCCESS
            button = Button(pygame.Rect(self.world_panel.rect.x + i * 112,
                                        self.world_panel.rect.bottom + 14, 104, 40), names[i],
                            color, hover, theme.TEXT_ON_BLUE)
            button.font = self.small_font
            self.buttons[names[i]] = button
        self.save_button = Button(pygame.Rect(self.world_panel.rect.right - 186,
                                             self.world_panel.rect.bottom + 14, 186, 40), "",
                                  theme.SECONDARY, theme.SECONDARY_HOVER, theme.TEXT_ON_BEIGE)

        # original icons
        self.images = {
            "maps": self._load_image("simulation.png", (28, 27)),
            "data": self._load_image("info_symbol.png", (27, 27)),
            "control": self._load_image("programming.png", (23, 21)),
            "save": self._load_image("save_symbol.png", (24, 24)),
        }

    def _load_image(self, name, size):
        image = pygame.image.load(str(theme.GRAPHICS_DIR / name)).convert_alpha()
        return pygame.transform.smoothscale(image, size)

    def _update_buttons(self, engine_ready, playing):
        programmed = self.control_mode == "Programming"
        self.buttons["Run"].enabled = engine_ready and not playing and programmed
        self.buttons["Pause"].enabled = engine_ready and playing and programmed
        self.buttons["Reset"].enabled = engine_ready
        self.buttons["Step"].enabled = engine_ready and not playing and programmed

    def _update_mode_buttons(self, playing):
        for mode, button in self.mode_buttons.items():
            button.enabled = not playing
            if self.control_mode == mode:
                button.color = theme.SECONDARY
                button.hover_color = theme.SECONDARY_HOVER
                button.text_color = theme.TEXT_ON_BEIGE
            else:
                button.color = theme.BACKGROUND
                button.hover_color = theme.PANEL_BACKGROUND
                button.text_color = theme.TEXT_ON_BEIGE

    def handle_event(self, event, engine_ready=False, playing=False):
        # select map
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and not playing:
                for i in range(len(self.cards)):
                    if self.cards[i].collidepoint(event.pos):
                        if self.selected_map != self.map_ids[i]:
                            self.selected_map = self.map_ids[i]
                            return "Map changed"
                        return None

        # control mode buttons
        self._update_mode_buttons(playing)
        for mode, button in self.mode_buttons.items():
            if button.handle_event(event):
                if self.control_mode != mode:
                    self.control_mode = mode
                    return "Mode changed"
                return None

        # simulation buttons
        self._update_buttons(engine_ready, playing)
        for action, button in self.buttons.items():
            if button.handle_event(event):
                return action
        if self.save_button.handle_event(event):
            return "Save project"
        return None

    def _draw_text(self, surface, text, x, y, font=None, color=None):
        if font is None:
            font = self.font
        if color is None:
            color = theme.TEXT_ON_BEIGE
        label = font.render(text, True, color)
        surface.blit(label, (x, y))

    def _draw_maps(self, surface):
        # map cards
        for i in range(len(self.cards)):
            card = self.cards[i]
            map_id = self.map_ids[i]
            selected = self.selected_map == map_id
            color = theme.PANEL_BACKGROUND
            border = theme.BORDER_COLOR
            if selected:
                color = theme.BACKGROUND
                border = theme.SECONDARY
            pygame.draw.rect(surface, color, card, 0, 10)
            pygame.draw.rect(surface, border, card, 3 if selected else 1, 10)
            thumbnail = self.thumbnails.get(map_id)
            if thumbnail is not None:
                surface.blit(thumbnail, thumbnail.get_rect(center=(card.x + 54, card.centery)))
            self._draw_text(surface, self.map_names[i], card.x + 112, card.y + 16)

    def _draw_data(self, surface, engine, runner, goal):
        # simulation values
        state = "PREVIEW"
        speed = "-"
        position = "-"
        direction = "-"
        block = "-"
        goal_text = "-"
        if runner is not None and self.control_mode == "Programming":
            state = runner.state.value
            if len(runner.instructions) > 0:
                block = str(min(runner.index + 1, len(runner.instructions))) + " / " + str(len(runner.instructions))
            else:
                block = "0 / 0"
        elif engine is not None and self.control_mode == "Keyboard":
            state = "MANUAL"
        if engine is not None:
            snapshot = engine.get_snapshot()
            robot = snapshot["robot"]
            x, y = robot["position"]
            position = f"{x:.0f}, {y:.0f}"
            direction = f"{degrees(robot['angle']):.0f}°"
            speed = f"{hypot(*robot['velocity']):.1f} u/s"
            if snapshot["goal"] is not None:
                goal_text = "Reached" if goal else "Not reached"

        x = self.data_panel.rect.x + 20
        y = self.data_panel.rect.y + 65
        row_spacing = 32

        names = ["State", "Speed", "Position", "Direction", "Block", "Goal"]
        values = [state, speed, position, direction, block, goal_text]

        for index, (name, value) in enumerate(zip(names, values)):
            row_y = y + index * row_spacing

            self._draw_text(
                surface, name + ":", x, row_y, self.data_font
            )
            self._draw_text(
                surface, value, x + 116, row_y,
                self.data_font, theme.PRIMARY
            )

            if index < len(names) - 1:
                pygame.draw.line(
                    surface,
                    theme.BORDER_COLOR,
                    (x, row_y + 25),
                    (self.data_panel.rect.right - 20, row_y + 25),
                    1
                )

    def _draw_control_mode(self, surface):
        # control mode selection
        self.mode_panel.draw(surface)
        surface.blit(self.images["control"], (self.mode_panel.rect.right - 42, self.mode_panel.rect.y + 15))
        for mode, button in self.mode_buttons.items():
            if button.enabled:
                button.draw(surface)
            else:
                color = theme.BACKGROUND
                if self.control_mode == mode:
                    color = theme.SECONDARY
                pygame.draw.rect(surface, color, button.rect, 0, theme.BUTTON_RADIUS)
            label = self.mode_font.render(mode, True, theme.TEXT_ON_BEIGE)
            if mode == "Programming":
                icon = self.images["control"]
                total_width = icon.get_width() + 6 + label.get_width()
                x = button.rect.centerx - total_width // 2
                surface.blit(icon, (x, button.rect.centery - icon.get_height() // 2))
                x += icon.get_width() + 6
            else:
                # keyboard icon
                total_width = 20 + 6 + label.get_width()
                x = button.rect.centerx - total_width // 2
                keyboard_rect = pygame.Rect(x, button.rect.centery - 7, 20, 14)
                pygame.draw.rect(surface, theme.TEXT_ON_BEIGE, keyboard_rect, 2, 3)
                pygame.draw.line(surface, theme.TEXT_ON_BEIGE, (keyboard_rect.x + 5, keyboard_rect.y + 5),
                                 (keyboard_rect.right - 4, keyboard_rect.y + 5), 2)
                pygame.draw.line(surface, theme.TEXT_ON_BEIGE, (keyboard_rect.x + 5, keyboard_rect.y + 9),
                                 (keyboard_rect.right - 4, keyboard_rect.y + 9), 2)
                x += 26
            surface.blit(label, (x, button.rect.centery - label.get_height() // 2))
        hint = "Robot follows your program blocks"
        if self.control_mode == "Keyboard":
            hint = "WASD / arrows to drive, E to grab"
        label = self.small_font.render(hint, True, theme.TEXT_ON_BEIGE)
        surface.blit(label, (self.mode_panel.rect.centerx - label.get_width() // 2,
                             self.mode_panel.rect.y + 126))

    def _draw_buttons(self, surface):
        for button in self.buttons.values():
            button.draw(surface)
        self.save_button.draw(surface)
        icon = self.images["save"]
        text = self.data_font.render("Save Project", True, theme.TEXT_ON_BEIGE)
        total_width = icon.get_width() + 10 + text.get_width()
        x = self.save_button.rect.centerx - total_width // 2
        surface.blit(icon, (x, self.save_button.rect.centery - icon.get_height() // 2))
        surface.blit(text, (x + icon.get_width() + 10,
                            self.save_button.rect.centery - text.get_height() // 2))

    def draw(self, surface, engine=None, runner=None, goal=False):
        playing = False
        if runner is not None:
            playing = runner.state.value == "RUNNING"
        self._update_buttons(engine is not None, playing)
        self._update_mode_buttons(playing)

        self.maps_panel.draw(surface)
        self.data_panel.draw(surface)
        self.world_panel.draw(surface)
        surface.blit(self.images["maps"], (self.maps_panel.rect.right - 44, self.maps_panel.rect.y + 12))
        surface.blit(self.images["data"], (self.data_panel.rect.right - 43, self.data_panel.rect.y + 14))
        surface.blit(self.images["maps"], (self.world_panel.rect.right - 44, self.world_panel.rect.y + 12))
        self._draw_maps(surface)
        self._draw_control_mode(surface)
        self._draw_data(surface, engine, runner, goal)

        pygame.draw.rect(surface, theme.PANEL_BACKGROUND, self.world_rect)
        self._draw_buttons(surface)