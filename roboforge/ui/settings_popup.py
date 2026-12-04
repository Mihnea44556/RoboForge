import json
from pathlib import Path

import pygame
from roboforge.ui import theme
from roboforge.ui.widgets import Button, Popup


class SettingsPopup:
    def __init__(self, rect):
        self.rect = rect.copy()
        self.settings_path = Path(__file__).resolve().parents[2] / "settings.json"
        self.values = {
            "show_fps": False,
            "show_info_notifications": True,
            "project_sort": "recent",
        }
        self.save_error = ""
        self._load_settings()

        # main popup
        popup_rect = pygame.Rect(0, 0, 640, 410)
        popup_rect.center = self.rect.center
        self.popup = Popup(popup_rect, "Settings")
        x = popup_rect.x
        y = popup_rect.y

        # fonts
        self.title_font = pygame.font.Font(str(theme.FONT_TITLE), 23)
        self.label_font = pygame.font.Font(str(theme.FONT_TITLE), 16)
        self.small_font = pygame.font.Font(str(theme.FONT_TITLE), 11)
        self.body_font = pygame.font.Font(str(theme.FONT_BODY), 12)
        self.button_font = pygame.font.Font(str(theme.FONT_TITLE), 14)

        # original icons
        self.fps_icon = self._load_image("simulation.png", (38, 38))
        self.info_icon = self._load_image("info_symbol.png", (42, 42))
        self.projects_icon = self._load_image("projects.png", (40, 40))

        # sections
        self.fps_row = pygame.Rect(x + 26, y + 75, 588, 86)
        self.info_row = pygame.Rect(x + 26, y + 170, 588, 86)
        self.sort_row = pygame.Rect(x + 26, y + 265, 588, 86)

        # controls
        self.fps_button = Button(pygame.Rect(self.fps_row.right - 137, self.fps_row.y + 23, 110, 40), "")
        self.info_button = Button(pygame.Rect(self.info_row.right - 137, self.info_row.y + 23, 110, 40), "")
        self.recent_button = Button(pygame.Rect(self.sort_row.right - 264, self.sort_row.y + 23, 108, 40), "")
        self.name_button = Button(pygame.Rect(self.sort_row.right - 148, self.sort_row.y + 23, 122, 40), "")

    def _load_image(self, name, size):
        image = pygame.image.load(str(theme.GRAPHICS_DIR / name)).convert_alpha()
        scale = min(size[0] / image.get_width(), size[1] / image.get_height())
        width = max(1, int(image.get_width() * scale))
        height = max(1, int(image.get_height() * scale))
        return pygame.transform.smoothscale(image, (width, height))

    def _load_settings(self):
        try:
            with self.settings_path.open("r", encoding="utf-8") as file:
                saved = json.load(file)
            if not isinstance(saved, dict):
                return
            if type(saved.get("show_fps")) is bool:
                self.values["show_fps"] = saved["show_fps"]
            if type(saved.get("show_info_notifications")) is bool:
                self.values["show_info_notifications"] = saved["show_info_notifications"]
            if saved.get("project_sort") in ("recent", "name"):
                self.values["project_sort"] = saved["project_sort"]
        except (OSError, ValueError):
            pass

    def _save_settings(self):
        try:
            with self.settings_path.open("w", encoding="utf-8") as file:
                json.dump(self.values, file, indent=4)
            self.save_error = ""
        except OSError:
            self.save_error = "Could not save your settings."

    def show(self):
        self.popup.show()

    def handle_event(self, event):
        if not self.popup.is_open:
            return False

        if self.fps_button.handle_event(event):
            self.values["show_fps"] = not self.values["show_fps"]
            self._save_settings()
            return True

        if self.info_button.handle_event(event):
            self.values["show_info_notifications"] = not self.values["show_info_notifications"]
            self._save_settings()
            return True

        if self.recent_button.handle_event(event):
            self.values["project_sort"] = "recent"
            self._save_settings()
            return True

        if self.name_button.handle_event(event):
            self.values["project_sort"] = "name"
            self._save_settings()
            return True

        self.popup.handle_event(event)
        return False

    def _draw_text(self, surface, text, x, y, font=None, color=None):
        if font is None:
            font = self.body_font
        if color is None:
            color = theme.TEXT_ON_BEIGE
        surface.blit(font.render(text, True, color), (x, y))

    def _draw_row(self, surface, rect, icon, section, label, description):
        pygame.draw.rect(surface, theme.BACKGROUND, rect, 0, 10)
        pygame.draw.rect(surface, theme.BORDER_COLOR, rect, 1, 10)
        surface.blit(icon, icon.get_rect(center=(rect.x + 42, rect.centery)))
        self._draw_text(surface, section, rect.x + 83, rect.y + 9,
                        self.small_font, theme.PRIMARY)
        self._draw_text(surface, label, rect.x + 83, rect.y + 29,
                        self.label_font)
        self._draw_text(surface, description, rect.x + 83, rect.y + 60,
                        self.body_font, (89, 99, 121))

    def _draw_toggle(self, surface, button, enabled):
        if enabled:
            color = theme.SECONDARY_HOVER if button.is_hovered else theme.SECONDARY
        else:
            color = theme.SELECTED_COLOR if button.is_hovered else (220, 224, 232)
        pygame.draw.rect(surface, color, button.rect, 0, 20)
        pygame.draw.rect(surface, theme.BORDER_COLOR, button.rect, 1, 20)
        circle_x = button.rect.right - 22 if enabled else button.rect.left + 22
        pygame.draw.circle(surface, theme.PANEL_BACKGROUND, (circle_x, button.rect.centery), 15)
        pygame.draw.circle(surface, theme.PRIMARY, (circle_x, button.rect.centery), 15, 2)
        label = "ON" if enabled else "OFF"
        label_x = button.rect.x + 14 if enabled else button.rect.x + 54
        self._draw_text(surface, label, label_x, button.rect.y + 12,
                        self.small_font, theme.TEXT_ON_BEIGE)

    def _draw_choice(self, surface, button, title, selected):
        if selected:
            color = theme.SECONDARY
        elif button.is_hovered:
            color = theme.SELECTED_COLOR
        else:
            color = theme.PANEL_BACKGROUND
        pygame.draw.rect(surface, color, button.rect, 0, 9)
        pygame.draw.rect(surface, theme.SECONDARY if selected else theme.BORDER_COLOR,
                         button.rect, 2 if selected else 1, 9)
        label = self.button_font.render(title, True, theme.TEXT_ON_BEIGE)
        surface.blit(label, label.get_rect(center=button.rect.center))

    def draw(self, surface):
        if not self.popup.is_open:
            return

        self.popup.draw(surface)

        # three preferences
        self._draw_row(surface, self.fps_row, self.fps_icon, "DISPLAY", "Show FPS Counter",
                       "Display live FPS on your screen.")
        self._draw_row(surface, self.info_row, self.info_icon, "NOTIFICATIONS", "Show Info Notifications",
                       "Tips can be hidden; errors stay visible.")
        self._draw_row(surface, self.sort_row, self.projects_icon, "MY PROJECTS", "Project Sorting",
                       "Sort your saved projects.")

        self._draw_toggle(surface, self.fps_button, self.values["show_fps"])
        self._draw_toggle(surface, self.info_button, self.values["show_info_notifications"])
        self._draw_choice(surface, self.recent_button, "Recent", self.values["project_sort"] == "recent")
        self._draw_choice(surface, self.name_button, "Name A-Z", self.values["project_sort"] == "name")

        # automatic saving
        footer_text = self.save_error if self.save_error else "Changes are saved automatically."
        footer_color = getattr(theme, "NOTIFICATION_ERROR", (180, 37, 55)) if self.save_error else theme.PRIMARY
        footer = self.body_font.render(footer_text, True, footer_color)
        surface.blit(footer, footer.get_rect(center=(self.popup.panel.rect.centerx,
                                                     self.popup.panel.rect.y + 381)))