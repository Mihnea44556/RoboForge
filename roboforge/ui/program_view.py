import pygame

from roboforge.core.programming import ATOMIC_OPS, INTERACTION_OPS, MAX_BLOCKS, OPS
from roboforge.ui import theme
from roboforge.ui.widgets import Button, Panel


def atomic_block(op="DRIVE"):
    return {"op": op, "power": 0.8, "duration": 1.0}


def new_block(op):
    if op in INTERACTION_OPS:
        return {"op": op}
    if op == "IF_OBSTACLE":
        return {"op": op, "distance": 90, "then": atomic_block("TURN_LEFT"), "else": atomic_block()}
    return atomic_block(op)


class ProgramView:
    VISIBLE_ROWS = 6

    def __init__(self, rect):
        x, y = rect.x + 20, rect.y + 24
        # main panels
        self.panels = [
            Panel(pygame.Rect(x, y, 275, rect.height - 48), "Block Palette", None, None, None, True, theme.PRIMARY),
            Panel(pygame.Rect(x + 295, y, 610, rect.height - 192), "Programming Workspace", None, None, None, True, theme.PRIMARY),
            Panel(pygame.Rect(x + 295, y + rect.height - 172, rect.width - 335, 124), "Robot Configuration", None, None, None, True, theme.PRIMARY),
            Panel(pygame.Rect(x + 925, y, rect.width - 965, rect.height - 192), "Block Settings", theme.SELECTED_COLOR, None, None, True, theme.PRIMARY),
        ]
        # block categories
        self.movement_rect = pygame.Rect(x + 14, y + 87, 108, 48)
        self.sensors_rect = pygame.Rect(x + 14, y + 155, 108, 48)
        self.all_rect = pygame.Rect(x + 14, y + 223, 108, 48)
        self.gripper_rect = pygame.Rect(x + 14, y + 291, 108, 48)
        self.selected_category = "All"
        self.palette = {
            op: Button(pygame.Rect(x + 132, y + 91 + i * 60, 130, 46), op)
            for i, op in enumerate(OPS)
        }
        self.rows = [pygame.Rect(x + 320, y + 175 + i * 49, 560, 43) for i in range(self.VISIBLE_ROWS)]
        # area for dropping blocks
        self.drop_rect = pygame.Rect(self.rows[0].x, self.rows[0].y, self.rows[0].width, self.VISIBLE_ROWS * 49)
        self.sequence = {
            action: Button(pygame.Rect(self.rows[0].x + 22 + i * 103, y + rect.height - 244, 97, 34), label)
            for i, (action, label) in enumerate([
                ("prev", "Page -"), ("next", "Page +"), ("up", "Move up"),
                ("down", "Move down"), ("delete", "Delete"),
            ])
        }
        settings_rect = self.panels[3].rect
        self.properties = {
            action: Button(pygame.Rect(settings_rect.x + 18 + (i % 2) * 140, settings_rect.y + 185 + (i // 2) * 96, 132, 34), label)
            for i, (action, label) in enumerate([
                ("power-", "Power -"), ("power+", "Power +"),
                ("duration-", "Time -"), ("duration+", "Time +"),
            ])
        }
        self.conditional = {
            action: Button(pygame.Rect(settings_rect.x + 18 + (i % 2) * 140, settings_rect.y + 372 + (i // 2) * 50, 132, 34), label)
            for i, (action, label) in enumerate([
                ("distance-", "Range -"), ("distance+", "Range +"),
                ("then", "Edit THEN"), ("else", "Edit ELSE"), ("op", "Change op"),
            ])
        }
        self.conditional["op"].rect.x = settings_rect.centerx - self.conditional["op"].rect.width // 2
        # main buttons
        self.clear_button = Button(pygame.Rect(self.panels[1].rect.right - 298, y + 9, 78, 34), "")
        self.test_button = Button(pygame.Rect(self.panels[1].rect.right - 210, y + 9, 192, 34), "")
        self.font = pygame.font.Font(str(theme.FONT_TITLE), 17)
        self.small_font = pygame.font.Font(str(theme.FONT_TITLE), 14)
        self.category_font = pygame.font.Font(str(theme.FONT_TITLE), 12)
        self.status_font = pygame.font.Font(str(theme.FONT_TITLE), 14)
        self.images = {
            "robot": self._load_image("robot_waving.png", (142, 138)),
            "programming": self._load_image("programming.png", (32, 27)),
            "simulation": self._load_image("simulation.png", (29, 27)),
            "test": self._load_image("simulation.png", (23, 21)),
            "bin": self._load_image("bin_symbol.png", (21, 21)),
            "settings": self._load_image("settings.png", (30, 30)),
            "category_wheel": self._load_image("wheel.png", (25, 25)),
            "category_sensor": self._load_image("front_sensor.png", (25, 25)),
            "category_gripper": self._load_image("gripper_open.png", (25, 25)),
            "category_all": self._load_image("programming.png", (25, 25)),
            "chassis": self._load_image("chassis.png", (44, 37)),
            "wheel": self._load_image("wheel.png", (42, 42)),
            "battery": self._load_image("battery.png", (42, 42)),
            "sensor": self._load_image("front_sensor.png", (43, 36)),
            "motor": self._load_image("wheel_side_view.png", (35, 44)),
            "gripper": self._load_image("gripper_open.png", (42, 32)),
        }
        for button in self.sequence.values():
            button.font = self.small_font
        for button in self.properties.values():
            button.font = self.small_font
        for button in self.conditional.values():
            button.font = self.small_font
        self.clear_button.font = self.small_font
        self.test_button.font = self.small_font
        self.selected = None
        self.offset = 0
        self.branch = "then"
        self.active_index = None
        self.locked = False
        # navigation
        self.page_request = None
        # drag and drop
        self.dragged_op = None
        self.dragged_index = None
        self.drag_start_pos = (0, 0)
        self.drag_active = False

    def _load_image(self, name, size):
        image = pygame.image.load(str(theme.GRAPHICS_DIR / name)).convert_alpha()
        return pygame.transform.smoothscale(image, size)

    def reset_selection(self):
        self.selected = None
        self.offset = 0
        self.branch = "then"

    def _select(self, index):
        self.selected = index
        self.offset = index // self.VISIBLE_ROWS * self.VISIBLE_ROWS
        self.branch = "then"

    def _property_controls(self, conditional):
        return {**self.properties, **(self.conditional if conditional else {})}

    def _visible(self, op):
        if self.selected_category == "Movement" and op not in ATOMIC_OPS:
            return False
        if self.selected_category == "Sensors" and op != "IF_OBSTACLE":
            return False
        if self.selected_category == "Gripper" and op not in INTERACTION_OPS:
            return False
        return True

    def _update_palette(self):
        i = 0
        for op, button in self.palette.items():
            button.is_pressed = False
            if self._visible(op):
                button.rect.y = self.panels[0].rect.y + 91 + i * 60
                i += 1

    def handle_event(self, event, program):
        # navigation buttons
        if self.test_button.handle_event(event):
            self.page_request = "Simulation"
            return False
        if self.locked:
            return False
        # clear program
        if self.clear_button.handle_event(event):
            program.clear()
            self.reset_selection()
            return True
        # select category or block
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.movement_rect.collidepoint(event.pos):
                self.selected_category = "Movement"
                self._update_palette()
                return False
            if self.sensors_rect.collidepoint(event.pos):
                self.selected_category = "Sensors"
                self._update_palette()
                return False
            if self.gripper_rect.collidepoint(event.pos):
                self.selected_category = "Gripper"
                self._update_palette()
                return False
            if self.all_rect.collidepoint(event.pos):
                self.selected_category = "All"
                self._update_palette()
                return False
            # drag block from palette
            for op, button in self.palette.items():
                if not self._visible(op):
                    continue
                button.enabled = len(program) < MAX_BLOCKS
                if button.enabled and button.rect.collidepoint(event.pos):
                    self.dragged_op = op
                    self.drag_start_pos = event.pos
            # drag block from workspace
            for index, row in enumerate(self.rows, self.offset):
                if index < len(program) and row.collidepoint(event.pos):
                    self.dragged_index = index
                    self.drag_start_pos = event.pos
                    self._select(index)
                    return False
        # check if drag is starting
        if event.type == pygame.MOUSEMOTION:
            if self.dragged_op is not None or self.dragged_index is not None:
                if abs(event.pos[0] - self.drag_start_pos[0]) > 8 or abs(event.pos[1] - self.drag_start_pos[1]) > 8:
                    self.drag_active = True
        # drop block in workspace
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            if self.drag_active:
                if self.dragged_op is not None:
                    op = self.dragged_op
                    self.palette[op].is_pressed = False
                    self.dragged_op = None
                    self.drag_active = False
                    if self.drop_rect.collidepoint(event.pos) and len(program) < MAX_BLOCKS:
                        block = new_block(op)
                        index = self.offset + (event.pos[1] - self.rows[0].y + 24) // 49
                        index = min(len(program), max(0, index))
                        program.insert(index, block)
                        self._select(index)
                        return True
                # change position of dragged block
                elif self.dragged_index is not None:
                    current = self.dragged_index
                    self.dragged_index = None
                    self.drag_active = False
                    if self.drop_rect.collidepoint(event.pos):
                        target = self.offset + (event.pos[1] - self.rows[0].y + 24) // 49
                        target = min(len(program) - 1, max(0, target))
                        if current != target:
                            block = program.pop(current)
                            program.insert(target, block)
                            self._select(target)
                            return True
            self.dragged_op = None
            self.dragged_index = None
            self.drag_active = False
        for op, button in self.palette.items():
            if not self._visible(op):
                continue
            button.enabled = len(program) < MAX_BLOCKS
            if button.handle_event(event):
                block = new_block(op)
                program.append(block)
                self._select(len(program) - 1)
                return True
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for index, row in enumerate(self.rows, self.offset):
                if index < len(program) and row.collidepoint(event.pos):
                    self._select(index)
                    return False
        for action, button in self.sequence.items():
            if button.handle_event(event):
                return self._edit_sequence(action, program)
        if self.selected is None or self.selected >= len(program):
            return False
        block = program[self.selected]
        if block["op"] in INTERACTION_OPS:
            return False
        for action, button in self._property_controls(block["op"] == "IF_OBSTACLE").items():
            if button.handle_event(event):
                return self._edit_property(block, action)
        return False

    def _edit_sequence(self, action, program):
        if action in ("prev", "next"):
            last_page = max(0, len(program) - 1) // self.VISIBLE_ROWS * self.VISIBLE_ROWS
            delta = -self.VISIBLE_ROWS if action == "prev" else self.VISIBLE_ROWS
            self.offset = min(last_page, max(0, self.offset + delta))
            return False
        if self.selected is None:
            return False
        current = self.selected
        if action == "delete":
            del program[current]
            if program:
                self._select(min(current, len(program) - 1))
            else:
                self.reset_selection()
            return True
        target = current + (-1 if action == "up" else 1)
        if 0 <= target < len(program):
            program[current], program[target] = program[target], program[current]
            self._select(target)
            return True
        return False

    def _edit_property(self, block, action):
        conditional = block["op"] == "IF_OBSTACLE"
        atomic = block[self.branch] if conditional else block
        if action in ("then", "else"):
            self.branch = action
            return False
        if action == "op":
            atomic["op"] = ATOMIC_OPS[(ATOMIC_OPS.index(atomic["op"]) + 1) % len(ATOMIC_OPS)]
            return True
        field, direction = action[:-1], action[-1]
        low, high, increment = {"power": (0, 1, 0.05), "duration": (0.1, 3, 0.1), "distance": (10, 140, 5)}[field]
        target = block if field == "distance" else atomic
        delta = increment if direction == "+" else -increment
        target[field] = min(high, max(low, round(target[field] + delta, 2)))
        return True

    def _label(self, surface, text, pos):
        surface.blit(self.font.render(text, True, theme.TEXT_ON_BEIGE), pos)

    # buttons with icons
    def _draw_action_button(self, surface, button, text, icon):
        button.draw(surface)
        label = self.small_font.render(text, True, theme.TEXT_ON_BEIGE)
        image = self.images[icon]
        width = image.get_width() + 6 + label.get_width()
        x = button.rect.centerx - width // 2
        y = button.rect.centery - image.get_height() // 2
        surface.blit(image, (x, y))
        surface.blit(label, (x + image.get_width() + 6, button.rect.centery - label.get_height() // 2))

    # block category design
    def _draw_category(self, surface, rect, text, icon):
        if self.selected_category == text:
            pygame.draw.rect(surface, theme.PRIMARY, rect, 0, 10)
            text_color = theme.TEXT_ON_BLUE
        else:
            pygame.draw.rect(surface, theme.BACKGROUND, rect, 0, 10)
            text_color = theme.TEXT_ON_BEIGE
        pygame.draw.rect(surface, theme.BORDER_COLOR, rect, 1, 10)
        surface.blit(self.images[icon], (rect.x + 7, rect.y + 11))
        label = self.category_font.render(text, True, text_color)
        surface.blit(label, (rect.x + 35, rect.y + 16))

    # scratch block design
    def _draw_block(self, surface, rect, op, details="", selected=False, active=False):
        color = theme.PROGRAM_DRIVE
        if op == "TURN_LEFT":
            color = theme.PROGRAM_LEFT
        elif op == "TURN_RIGHT":
            color = theme.PROGRAM_RIGHT
        elif op == "IF_OBSTACLE":
            color = theme.PROGRAM_SENSOR
        elif op == "GRAB":
            color = theme.PROGRAM_GRAB
        elif op == "RELEASE":
            color = theme.PROGRAM_RELEASE
        pygame.draw.rect(surface, color, rect, 0, 10)
        pygame.draw.rect(surface, color, pygame.Rect(rect.x + 22, rect.y - 5, 28, 12), 0, 4)
        text_color = theme.TEXT_ON_BLUE
        if op in ("TURN_RIGHT", "IF_OBSTACLE", "RELEASE"):
            text_color = theme.TEXT_ON_BEIGE
        if selected:
            pygame.draw.rect(surface, theme.SECONDARY, rect, 3, 10)
        if active:
            pygame.draw.rect(surface, theme.TEXT_ON_BEIGE, rect, 3, 10)
        name = op
        if op == "DRIVE":
            name = "Move Forward"
        elif op == "TURN_LEFT":
            name = "Turn Left"
        elif op == "TURN_RIGHT":
            name = "Turn Right"
        elif op == "IF_OBSTACLE":
            name = "If Obstacle Ahead"
        elif op == "GRAB":
            name = "Grab"
        elif op == "RELEASE":
            name = "Release"
        font = self.font
        if rect.width < 200:
            font = self.small_font
            if op == "IF_OBSTACLE":
                name = "If Obstacle"
        text = font.render(name, True, text_color)
        surface.blit(text, (rect.x + 12, rect.y + (rect.height - text.get_height()) // 2))
        if details != "":
            value = self.small_font.render(details, True, theme.TEXT_ON_BEIGE)
            value_rect = pygame.Rect(rect.right - value.get_width() - 22, rect.centery - 14, value.get_width() + 14, 28)
            pygame.draw.rect(surface, theme.PANEL_BACKGROUND, value_rect, 0, 9)
            surface.blit(value, (value_rect.x + 7, value_rect.y + 6))

    # robot configuration bar
    def _draw_robot_info(self, surface, config):
        panel = self.panels[2].rect

        if config is None:
            self._label(
                surface,
                "Robot details available when connected to Builder.",
                (panel.x + 22, panel.y + 79)
            )
            return

        items = (
            ("chassis", "Chassis", True),
            ("wheel", "Wheels", config.wheels),
            ("battery", "Battery", config.battery),
            ("sensor", "Sensor", config.front_sensor),
            ("gripper", "Gripper", config.gripper)
        )

        spacing = (panel.width - 32) / 6
        y = panel.y + 72

        for index, (icon, name, installed) in enumerate(items):
            x = round(panel.x + 16 + index * spacing)
            self._draw_status(surface, icon, name, installed, x, y)

        motor_x = round(panel.x + 16 + 5 * spacing)
        surface.blit(self.images["motor"], (motor_x, y - 4))
        surface.blit(
            self.status_font.render("Motor", True, theme.TEXT_ON_BEIGE),
            (motor_x + 49, y)
        )
        surface.blit(
            self.small_font.render(
                f"{config.motor_power:.1f}x",
                True,
                theme.PRIMARY
            ),
            (motor_x + 49, y + 23)
        )

    def _draw_status(self, surface, icon, name, installed, x, y):
        surface.blit(self.images[icon], (x, y))
        surface.blit(self.status_font.render(name, True, theme.TEXT_ON_BEIGE), (x + 49, y))
        if installed:
            text = "ON"
            color = theme.SUCCESS
        else:
            text = "OFF"
            color = theme.ERROR
        surface.blit(self.small_font.render(text, True, color), (x + 49, y + 23))

    def draw(self, surface, program, config=None):
        for panel in self.panels:
            panel.draw(surface)
        surface.blit(self.images["programming"], (self.panels[0].rect.right - 43, self.panels[0].rect.y + 12))
        surface.blit(self.images["settings"], (self.panels[3].rect.right - 45, self.panels[3].rect.y + 11))
        self._draw_category(surface, self.movement_rect, "Movement", "category_wheel")
        self._draw_category(surface, self.sensors_rect, "Sensors", "category_sensor")
        self._draw_category(surface, self.all_rect, "All", "category_all")
        self._draw_category(surface, self.gripper_rect, "Gripper", "category_gripper")
        for op, button in self.palette.items():
            if not self._visible(op):
                continue
            button.enabled = not self.locked and len(program) < MAX_BLOCKS
            self._draw_block(surface, button.rect, op)
        # palette robot image
        panel = self.panels[0].rect
        hint_top = panel.bottom - 64

        control_bottom = max(
            self.movement_rect.bottom,
            self.sensors_rect.bottom,
            self.all_rect.bottom,
            self.gripper_rect.bottom,
            *(
                button.rect.bottom
                for op, button in self.palette.items()
                if self._visible(op)
            )
        )

        image_area = pygame.Rect(
            panel.x + 12,
            control_bottom + 12,
            panel.width - 24,
            max(1, hint_top - control_bottom - 36)
        )

        original = self.images["robot"]
        scale = min(
            1.0,
            image_area.width / original.get_width(),
            image_area.height / original.get_height()
        )
        size = (
            max(1, round(original.get_width() * scale)),
            max(1, round(original.get_height() * scale))
        )
        image = pygame.transform.smoothscale(original, size)
        surface.blit(image, image.get_rect(center=image_area.center))

        for index, line in enumerate(("Drag blocks", "into workspace")):
            text = self.font.render(line, True, theme.TEXT_ON_BEIGE)
            rect = text.get_rect(
                midtop=(
                    panel.centerx,
                    hint_top + index * self.font.get_linesize()
                )
            )
            surface.blit(text, rect)
        for button in self.sequence.values():
            button.enabled = not self.locked
            button.draw(surface)
        self.clear_button.enabled = not self.locked
        self._draw_action_button(surface, self.clear_button, "Clear", "bin")
        self._draw_action_button(surface, self.test_button, "Test in Simulation", "test")
        # workspace title and start block
        start_rect = pygame.Rect(self.rows[0].x, self.rows[0].y - 58, self.rows[0].width, 44)
        pygame.draw.rect(surface, theme.SECONDARY, start_rect, 0, 10)
        surface.blit(self.images["simulation"], (start_rect.x + 12, start_rect.y + 8))
        surface.blit(self.font.render("WHEN STARTED", True, theme.TEXT_ON_BEIGE), (start_rect.x + 52, start_rect.y + 12))
        # program blocks
        for index, row in enumerate(self.rows, self.offset):
            if index >= len(program):
                break
            block = program[index]
            details = (
                f"{block['distance']:g} units" if block["op"] == "IF_OBSTACLE"
                else "" if block["op"] in INTERACTION_OPS
                else f"{block['power']:.2f} power   {block['duration']:.1f} s"
            )
            self._draw_block(surface, row, block["op"], details, index == self.selected, index == self.active_index)
        # block while dragging
        if self.drag_active:
            op = self.dragged_op
            if op is None and self.dragged_index is not None:
                op = program[self.dragged_index]["op"]
            if op is not None:
                rect = pygame.Rect(pygame.mouse.get_pos()[0] - 88, pygame.mouse.get_pos()[1] - 23, 176, 46)
                self._draw_block(surface, rect, op)
        if len(program) == 0:
            self._label(surface, "Drag a block here to start!", (self.rows[0].x + 16, self.rows[0].y + 12))
        self._draw_robot_info(surface, config)
        # selected block settings
        panel = self.panels[3].rect
        if self.selected is None or self.selected >= len(program):
            self._label(surface, "Select a block", (panel.x + 30, panel.y + 145))
            self._label(surface, "to edit its values.", (panel.x + 30, panel.y + 175))
            return
        block = program[self.selected]
        conditional = block["op"] == "IF_OBSTACLE"
        atomic = block[self.branch] if conditional else block
        if block["op"] in INTERACTION_OPS:
            surface.blit(self.images["category_gripper"], (panel.x + 20, panel.y + 78))
            self._label(surface, block["op"].title(), (panel.x + 54, panel.y + 79))
            return
        icon = "category_sensor" if conditional else "category_wheel"
        surface.blit(self.images[icon], (panel.x + 20, panel.y + 78))
        name = block["op"]
        if name == "DRIVE":
            name = "Move Forward"
        elif name == "TURN_LEFT":
            name = "Turn Left"
        elif name == "TURN_RIGHT":
            name = "Turn Right"
        elif name == "IF_OBSTACLE":
            name = "Obstacle Ahead"
        self._label(surface, name, (panel.x + 54, panel.y + 79))
        if conditional:
            branch_name = atomic["op"].replace("_", " ").title()
            self._label(surface, self.branch.upper() + ": " + branch_name, (panel.x + 20, panel.y + 114))
        for button in self._property_controls(conditional).values():
            button.enabled = not self.locked
            button.draw(surface)
        self._label(surface, f"Power  {atomic['power']:.2f}", (panel.x + 20, panel.y + 150))
        self._label(surface, f"Duration  {atomic['duration']:.1f} s", (panel.x + 20, panel.y + 246))
        if conditional:
            self._label(surface, f"Range  {block['distance']:g} units", (panel.x + 20, panel.y + 343))