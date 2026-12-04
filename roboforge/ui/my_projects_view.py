import pygame
from roboforge.ui import theme
from roboforge.ui.widgets import Button, Panel, Popup


class MyProjectsView:
    def __init__(self, rect):
        self.rect = rect.copy()
        x = self.rect.x + 20
        y = self.rect.y + 24

        # main panels
        self.banner_rect = pygame.Rect(x, y, 1240, 148)
        self.projects_panel = Panel(pygame.Rect(x, y + 164, 890, 512), "Saved Projects",
                                    None, None, None, True, theme.PRIMARY)
        self.details_panel = Panel(pygame.Rect(x + 910, y + 164, 330, 512), "Project Details",
                                   None, None, None, True, theme.PRIMARY)

        self.error_color = getattr(theme, "NOTIFICATION_ERROR", (180, 37, 55))
        self.title_font = pygame.font.Font(str(theme.FONT_TITLE), 30)
        self.name_font = pygame.font.Font(str(theme.FONT_TITLE), 18)
        self.body_font = pygame.font.Font(str(theme.FONT_BODY_MEDIUM), 14)
        self.small_font = pygame.font.Font(str(theme.FONT_BODY), 12)
        self.button_font = pygame.font.Font(str(theme.FONT_TITLE), 15)

        # original images
        self.folder_image = self._load_image("projects.png", (40, 37))
        self.add_image = self._load_image("projects_add_symbol.png", (29, 29))
        self.save_image = self._load_image("save_symbol.png", (28, 28))
        self.delete_image = self._load_image("bin_symbol.png", (21, 21))
        self.warning_image = self._load_image("error_symbol.png", (66, 66))
        self.robot_images = [
            self._load_image("robot_nerdy.png", (105, 102)),
            self._load_image("robot_reading.png", (90, 112)),
            self._load_image("robot_waving.png", (110, 108)),
            self._load_image("robot_idea.png", (93, 110)),
        ]
        self.banner_robot = self._load_image("robot_waving.png", (126, 128))

        # project cards
        self.cards = []
        for row in range(3):
            for col in range(2):
                self.cards.append(pygame.Rect(self.projects_panel.rect.x + 18 + col * 438,
                                               self.projects_panel.rect.y + 68 + row * 136, 420, 118))
        self.selected_id = None
        self.active_id = None
        self.current_name = "Scout-01"
        self.page = 0
        self.previous_button = Button(pygame.Rect(self.projects_panel.rect.right - 152,
                                                  self.projects_panel.rect.bottom - 34, 62, 27), "<")
        self.next_button = Button(pygame.Rect(self.projects_panel.rect.right - 78,
                                              self.projects_panel.rect.bottom - 34, 62, 27), ">")

        # project actions
        self.new_button = Button(pygame.Rect(x + 728, y + 79, 220, 48), "")
        self.save_button = Button(pygame.Rect(x + 962, y + 79, 252, 48), "",
                                  theme.PANEL_BACKGROUND, theme.BACKGROUND, theme.TEXT_ON_BEIGE)
        self.save_as_button = Button(pygame.Rect(x + 1078, y + 23, 136, 40), "Save As")
        self.demo_button = Button(pygame.Rect(x + 930, y + 23, 136, 40), "Load Demo")
        self.legacy_button = Button(pygame.Rect(x + 728, y + 23, 190, 40), "Open Legacy Save")
        self.open_button = Button(pygame.Rect(self.details_panel.rect.x + 20,
                                              self.details_panel.rect.y + 370, 290, 44), "Open Project")
        self.rename_button = Button(pygame.Rect(self.details_panel.rect.x + 20,
                                                self.details_panel.rect.y + 430, 164, 42), "Rename",
                                    theme.PRIMARY, theme.PRIMARY_HOVER, theme.TEXT_ON_BLUE)
        self.delete_button = Button(pygame.Rect(self.details_panel.rect.x + 196,
                                                self.details_panel.rect.y + 430, 114, 42), "",
                                    theme.PANEL_BACKGROUND, theme.BACKGROUND, theme.TEXT_ON_BEIGE)
        self.open_button.font = self.button_font
        self.rename_button.font = self.button_font
        self.delete_button.font = self.button_font

        # project popup
        self.name_popup = Popup(pygame.Rect(self.rect.centerx - 280, self.rect.centery - 160, 560, 320),
                                "New Project")
        self.delete_popup = Popup(pygame.Rect(self.rect.centerx - 232, self.rect.centery - 135, 464, 270),
                                  "Delete Project?")
        self.popup = self.name_popup
        self.dialog_mode = None
        self.input_text = ""
        self.dialog_error = ""
        self.input_rect = pygame.Rect(self.popup.panel.rect.x + 36,
                                      self.popup.panel.rect.y + 145, 488, 48)
        self.confirm_button = Button(pygame.Rect(self.popup.panel.rect.right - 200,
                                                 self.popup.panel.rect.bottom - 64, 164, 40), "Create")
        self.cancel_button = Button(pygame.Rect(self.popup.panel.rect.x + 36,
                                                self.popup.panel.rect.bottom - 64, 164, 40), "Cancel",
                                    theme.PRIMARY, theme.PRIMARY_HOVER, theme.TEXT_ON_BLUE)

    def _load_image(self, name, size):
        image = pygame.image.load(str(theme.GRAPHICS_DIR / name)).convert_alpha()
        scale = min(size[0] / image.get_width(), size[1] / image.get_height())
        width = max(1, int(image.get_width() * scale))
        height = max(1, int(image.get_height() * scale))
        return pygame.transform.smoothscale(image, (width, height))

    def _draw_text(self, surface, text, x, y, font=None, color=None):
        if font is None:
            font = self.body_font
        if color is None:
            color = theme.TEXT_ON_BEIGE
        surface.blit(font.render(str(text), True, color), (x, y))

    def _short_text(self, text, font, width):
        if font.size(text)[0] <= width:
            return text
        while text and font.size(text + "...")[0] > width:
            text = text[:-1]
        return text + "..."

    def _selected_project(self, projects):
        for project in projects:
            if project["id"] == self.selected_id:
                return project
        return None

    def _project_robot(self, project):
        # same robot on card and in details
        index = sum(ord(char) for char in project["id"]) % len(self.robot_images)
        return self.robot_images[index]

    def _open_dialog(self, mode, name=""):
        self.dialog_mode = mode
        self.input_text = name
        self.dialog_error = ""
        titles = {"new": "New Project", "save_as": "Save Project",
                  "rename": "Rename Project", "delete": "Delete Project?"}
        buttons = {"new": "Create", "save_as": "Save", "rename": "Rename", "delete": ""}
        self.popup = self.delete_popup if mode == "delete" else self.name_popup
        self.popup.panel.title = titles[mode]
        self.confirm_button.text = buttons[mode]

        if mode == "delete":
            self.confirm_button.color = (255, 229, 224)
            self.confirm_button.hover_color = (255, 210, 204)
            self.confirm_button.text_color = self.error_color
            self.cancel_button.rect = pygame.Rect(self.popup.panel.rect.centerx - 144,
                                                   self.popup.panel.rect.bottom - 62, 134, 40)
            self.confirm_button.rect = pygame.Rect(self.popup.panel.rect.centerx + 10,
                                                    self.popup.panel.rect.bottom - 62, 134, 40)
        else:
            self.confirm_button.color = theme.SECONDARY
            self.confirm_button.hover_color = theme.SECONDARY_HOVER
            self.confirm_button.text_color = theme.TEXT_ON_BEIGE
            self.cancel_button.rect = pygame.Rect(self.popup.panel.rect.x + 36,
                                                   self.popup.panel.rect.bottom - 64, 164, 40)
            self.confirm_button.rect = pygame.Rect(self.popup.panel.rect.right - 200,
                                                    self.popup.panel.rect.bottom - 64, 164, 40)

        self.confirm_button.is_pressed = False
        self.cancel_button.is_pressed = False
        self.popup.show()

    def show_save_dialog(self, name=""):
        self._open_dialog("save_as", name)

    def _submit_dialog(self):
        if self.dialog_mode == "delete":
            action = ("delete", self.selected_id)
        else:
            name = self.input_text.strip()
            if not name:
                self.dialog_error = "Please enter a project name."
                return None
            if self.dialog_mode == "rename":
                action = ("rename", self.selected_id, name)
            else:
                action = (self.dialog_mode, name)
        self.popup.is_open = False
        self.dialog_mode = None
        return action

    def _handle_popup(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                return self._submit_dialog()
            if event.key == pygame.K_BACKSPACE and self.dialog_mode != "delete":
                self.input_text = self.input_text[:-1]
            elif self.dialog_mode != "delete":
                char = getattr(event, "unicode", "")
                if char.isprintable() and len(self.input_text) < 24:
                    if char.isalnum() or char in " -_":
                        self.input_text += char
        if self.cancel_button.handle_event(event):
            self.popup.is_open = False
            self.dialog_mode = None
            return None
        if self.confirm_button.handle_event(event):
            return self._submit_dialog()
        self.popup.handle_event(event)
        if not self.popup.is_open:
            self.dialog_mode = None
        return None

    def handle_event(self, event, projects):
        if self.popup.is_open:
            return self._handle_popup(event)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i in range(len(self.cards)):
                index = self.page * 6 + i
                if index < len(projects) and self.cards[i].collidepoint(event.pos):
                    self.selected_id = projects[index]["id"]
                    return None

        self.previous_button.enabled = self.page > 0
        self.next_button.enabled = (self.page + 1) * 6 < len(projects)
        if self.previous_button.handle_event(event):
            self.page -= 1
            return None
        if self.next_button.handle_event(event):
            self.page += 1
            return None

        if self.save_as_button.handle_event(event):
            self.show_save_dialog(self.current_name)
            return None
        if self.demo_button.handle_event(event):
            return ("demo",)
        if self.legacy_button.handle_event(event):
            return ("legacy",)
        if self.new_button.handle_event(event):
            self._open_dialog("new")
            return None
        if self.save_button.handle_event(event):
            if self.active_id is None:
                self.show_save_dialog(self.current_name)
            else:
                return ("save", self.active_id)
            return None

        selected = self._selected_project(projects)
        self.open_button.enabled = selected is not None
        self.rename_button.enabled = selected is not None
        self.delete_button.enabled = selected is not None
        if self.open_button.handle_event(event):
            return ("open", self.selected_id)
        if self.rename_button.handle_event(event):
            self._open_dialog("rename", selected["name"])
            return None
        if self.delete_button.handle_event(event):
            self._open_dialog("delete", selected["name"])
            return None
        return None

    def _draw_banner(self, surface):
        pygame.draw.rect(surface, theme.PRIMARY, self.banner_rect, 0, 14)
        pygame.draw.rect(surface, theme.SECONDARY, self.banner_rect, 2, 14)
        surface.blit(self.folder_image, (self.banner_rect.x + 28, self.banner_rect.y + 23))
        self._draw_text(surface, "My Projects", self.banner_rect.x + 80,
                        self.banner_rect.y + 20, self.title_font, theme.TEXT_ON_BLUE)
        self._draw_text(surface, "Your robot ideas, saved in one place.",
                        self.banner_rect.x + 32, self.banner_rect.y + 84,
                        self.body_font, theme.TEXT_ON_BLUE)
        surface.blit(self.banner_robot, (self.banner_rect.x + 565, self.banner_rect.y + 10))
        self.save_as_button.draw(surface)
        self.demo_button.draw(surface)
        self.legacy_button.draw(surface)
        self.new_button.draw(surface)
        self.save_button.draw(surface)
        self._draw_icon_button(surface, self.new_button, self.add_image, "New Project")
        self._draw_icon_button(surface, self.save_button, self.save_image, "Save Current")

    def _draw_icon_button(self, surface, button, icon, title, color=None):
        if color is None:
            color = theme.TEXT_ON_BEIGE
        label = self.button_font.render(title, True, color)
        width = icon.get_width() + 10 + label.get_width()
        x = button.rect.centerx - width // 2
        surface.blit(icon, icon.get_rect(midleft=(x, button.rect.centery)))
        surface.blit(label, label.get_rect(midleft=(x + icon.get_width() + 10, button.rect.centery)))

    def _draw_cards(self, surface, projects):
        visible = projects[self.page * 6:(self.page + 1) * 6]
        for i in range(len(visible)):
            project = visible[i]
            card = self.cards[i]
            selected = project["id"] == self.selected_id
            color = (255, 241, 191) if selected else theme.BACKGROUND
            border = theme.SECONDARY if selected else theme.BORDER_COLOR
            pygame.draw.rect(surface, color, card, 0, 12)
            pygame.draw.rect(surface, border, card, 3 if selected else 1, 12)
            if selected:
                pygame.draw.rect(surface, theme.SECONDARY,
                                 pygame.Rect(card.x, card.y + 13, 6, card.height - 26), 0, 3)
            robot = self._project_robot(project)
            surface.blit(robot, robot.get_rect(center=(card.x + 64, card.centery)))
            tx = card.x + 124
            name = self._short_text(project["name"], self.name_font, card.width - 143)
            self._draw_text(surface, name, tx, card.y + 15, self.name_font)
            self._draw_text(surface, "Updated: " + project["updated"], tx, card.y + 53, self.small_font)
            badge = pygame.Rect(tx, card.y + 82, 113, 26)
            pygame.draw.rect(surface, theme.SECONDARY if selected else theme.SELECTED_COLOR,
                             badge, 0, 8)
            self._draw_text(surface, str(project["blocks"]) + " blocks", badge.x + 11,
                            badge.y + 5, self.small_font)
            if project["id"] == self.active_id:
                self._draw_text(surface, "OPEN", card.right - 58, card.y + 88,
                                self.small_font, theme.PRIMARY)

        if not projects:
            robot = self.robot_images[1]
            surface.blit(robot, robot.get_rect(center=(self.projects_panel.rect.centerx,
                                                        self.projects_panel.rect.y + 225)))
            message = self.name_font.render("No saved projects yet", True, theme.PRIMARY)
            surface.blit(message, message.get_rect(center=(self.projects_panel.rect.centerx,
                                                             self.projects_panel.rect.y + 325)))
            message = self.body_font.render("Create your first robot project above!", True, theme.TEXT_ON_BEIGE)
            surface.blit(message, message.get_rect(center=(self.projects_panel.rect.centerx,
                                                             self.projects_panel.rect.y + 360)))

        page_count = max(1, (len(projects) + 5) // 6)
        self._draw_text(surface, str(len(projects)) + " saved projects  |  Page " +
                        str(self.page + 1) + "/" + str(page_count),
                        self.projects_panel.rect.x + 20, self.projects_panel.rect.bottom - 29,
                        self.small_font)
        self.previous_button.enabled = self.page > 0
        self.next_button.enabled = (self.page + 1) * 6 < len(projects)
        self.previous_button.draw(surface)
        self.next_button.draw(surface)

    def _draw_details(self, surface, projects):
        selected = self._selected_project(projects)
        if selected is None:
            robot = self.robot_images[3]
            surface.blit(robot, robot.get_rect(center=(self.details_panel.rect.centerx,
                                                        self.details_panel.rect.y + 175)))
            label = self.name_font.render("Select a project", True, theme.PRIMARY)
            surface.blit(label, label.get_rect(center=(self.details_panel.rect.centerx,
                                                       self.details_panel.rect.y + 290)))
        else:
            pygame.draw.circle(surface, (255, 239, 177),
                               (self.details_panel.rect.centerx, self.details_panel.rect.y + 139), 76)
            robot = self._project_robot(selected)
            surface.blit(robot, robot.get_rect(center=(self.details_panel.rect.centerx,
                                                        self.details_panel.rect.y + 135)))
            name = self._short_text(selected["name"], self.name_font, 290)
            label = self.name_font.render(name, True, theme.PRIMARY)
            surface.blit(label, label.get_rect(center=(self.details_panel.rect.centerx,
                                                       self.details_panel.rect.y + 237)))
            pygame.draw.line(surface, theme.BORDER_COLOR,
                             (self.details_panel.rect.x + 20, self.details_panel.rect.y + 264),
                             (self.details_panel.rect.right - 20, self.details_panel.rect.y + 264), 1)
            self._draw_text(surface, "Robot: " + selected["robot"],
                            self.details_panel.rect.x + 24, self.details_panel.rect.y + 279, self.body_font)
            self._draw_text(surface, "Instructions: " + str(selected["blocks"]),
                            self.details_panel.rect.x + 24, self.details_panel.rect.y + 306, self.body_font)
            self._draw_text(surface, "Updated: " + selected["updated"],
                            self.details_panel.rect.x + 24, self.details_panel.rect.y + 333, self.small_font)
        self.open_button.enabled = selected != None
        self.rename_button.enabled = selected != None
        self.delete_button.enabled = selected != None
        self.open_button.draw(surface)
        self.rename_button.draw(surface)
        self.delete_button.draw(surface)
        if selected !=None:
            self._draw_icon_button(surface, self.delete_button, self.delete_image, "Delete", self.error_color)
        else:
            label = self.button_font.render("Delete", True, theme.BORDER_COLOR)
            surface.blit(label, label.get_rect(center=self.delete_button.rect.center))
        if selected is not None:
            gripper = "On" if selected["gripper"] else "Off"
            level = selected["level"].replace("_", " ").title()
            self._draw_text(surface, f"{level}  |  Gripper: {gripper}",
                            self.details_panel.rect.x + 20, self.details_panel.rect.bottom - 24,
                            self.small_font, theme.PRIMARY)

    def _draw_popup(self, surface):
        self.popup.draw(surface)
        x = self.popup.panel.rect.x + 36
        y = self.popup.panel.rect.y
        if self.dialog_mode == "delete":
            surface.blit(self.warning_image, (x, y + 97))
            self._draw_text(surface, "Delete this project?", x + 84, y + 89, self.name_font)
            name = self._short_text(self.input_text, self.body_font, 285)
            self._draw_text(surface, name, x + 84, y + 123, self.body_font, theme.PRIMARY)
            self._draw_text(surface, "This action cannot be undone.", x + 84,
                            y + 152, self.small_font, self.error_color)
        else:
            hints = {"new": "Choose a name for your new project.",
                     "save_as": "Save the current robot and program.",
                     "rename": "Enter the new project name."}
            self._draw_text(surface, hints[self.dialog_mode], x, y + 83, self.body_font)
            pygame.draw.rect(surface, theme.PANEL_BACKGROUND, self.input_rect, 0, 8)
            pygame.draw.rect(surface, theme.SECONDARY, self.input_rect, 2, 8)
            self._draw_text(surface, self.input_text, self.input_rect.x + 13,
                            self.input_rect.y + 14, self.body_font)
            if pygame.time.get_ticks() % 1000 < 500:
                caret_x = self.input_rect.x + 13 + self.body_font.size(self.input_text)[0]
                pygame.draw.line(surface, theme.PRIMARY,
                                 (caret_x + 2, self.input_rect.y + 11),
                                 (caret_x + 2, self.input_rect.y + 35), 2)
            self._draw_text(surface, self.dialog_error, x, y + 211,
                            self.small_font, self.error_color)
        self.cancel_button.draw(surface)
        self.confirm_button.draw(surface)
        if self.dialog_mode == "delete":
            self._draw_icon_button(surface, self.confirm_button, self.delete_image, "Delete", self.error_color)

    def draw(self, surface, projects):
        self._draw_banner(surface)
        self.projects_panel.draw(surface)
        self.details_panel.draw(surface)
        self._draw_cards(surface, projects)
        self._draw_details(surface, projects)

    def draw_popup(self, surface):
        if self.popup.is_open:
            self._draw_popup(surface)
