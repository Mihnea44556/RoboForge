import pygame

from roboforge.ui import theme

class HomeView:
    def __init__(self, rect: pygame.Rect):

        self.rect = rect.copy()
        self.title_font = pygame.font.Font(str(theme.FONT_TITLE), 38)
        self.card_font = pygame.font.Font(str(theme.FONT_TITLE), 26)
        self.text_font = pygame.font.Font(str(theme.FONT_BODY), 19)
        self.small_font = pygame.font.Font(str(theme.FONT_BODY), 16)
        self.label_font = pygame.font.Font(str(theme.FONT_TITLE), 17)
        self.motto_font = pygame.font.Font(str(theme.FONT_TITLE), 36)
        self.footer_font = pygame.font.Font(str(theme.FONT_BODY), 13)
        self.home_surface = pygame.Surface((self.rect.width, self.rect.height))
        self.home_surface.fill(theme.BACKGROUND)
        
        # main panel
        self.hero_rect = pygame.Rect(50, 38, 1180, 315)
        # page cards
        self.builder_rect = pygame.Rect(50, 390, 360, 240)
        self.programming_rect = pygame.Rect(460, 390, 360, 240)
        self.simulation_rect = pygame.Rect(870, 390, 360, 240)
        # settings
        self.settings_rect = pygame.Rect(self.rect.width - 90, self.rect.height - 75, 48, 48)

        # robot images
        self.robot_waving = pygame.image.load(str(theme.GRAPHICS_DIR / "robot_waving.png")).convert_alpha()
        scale = min(280 / self.robot_waving.get_width(), 280 / self.robot_waving.get_height())
        self.robot_waving = pygame.transform.smoothscale(self.robot_waving,
                                                         (int(self.robot_waving.get_width() * scale),
                                                          int(self.robot_waving.get_height() * scale)))
        self.robot_idea = pygame.image.load(str(theme.GRAPHICS_DIR / "robot_idea.png")).convert_alpha()
        scale = min(185 / self.robot_idea.get_width(), 185 / self.robot_idea.get_height())
        self.robot_idea = pygame.transform.smoothscale(self.robot_idea,
                                                       (int(self.robot_idea.get_width() * scale),
                                                        int(self.robot_idea.get_height() * scale)))
        self.robot_nerdy = pygame.image.load(str(theme.GRAPHICS_DIR / "robot_nerdy.png")).convert_alpha()
        scale = min(210 / self.robot_nerdy.get_width(), 210 / self.robot_nerdy.get_height())
        self.robot_nerdy = pygame.transform.smoothscale(self.robot_nerdy,
                                                        (int(self.robot_nerdy.get_width() * scale),
                                                         int(self.robot_nerdy.get_height() * scale)))
        # card icons
        self.builder_icon = pygame.image.load(str(theme.GRAPHICS_DIR / "builder.png")).convert_alpha()
        self.programming_icon = pygame.image.load(str(theme.GRAPHICS_DIR / "programming.png")).convert_alpha()
        self.simulation_icon = pygame.image.load(str(theme.GRAPHICS_DIR / "simulation.png")).convert_alpha()
        self.builder_icon = pygame.transform.smoothscale(self.builder_icon, (48, 48))
        self.programming_icon = pygame.transform.smoothscale(self.programming_icon, (48, 48))
        self.simulation_icon = pygame.transform.smoothscale(self.simulation_icon, (48, 48))
        self.settings_icon = pygame.image.load(str(theme.GRAPHICS_DIR / "settings.png")).convert_alpha()
        self.settings_icon = pygame.transform.smoothscale(self.settings_icon, (34, 34))
        self._create_home()

    def _create_home(self):
        # welcome panel
        pygame.draw.rect(self.home_surface, theme.PRIMARY, self.hero_rect, 0, 22)
        self._draw_text("BUILD  /  CODE  /  SIMULATE", 90, 72, self.label_font, theme.SECONDARY)
        self._draw_text("Welcome to RoboForge!", 90, 113, self.title_font, theme.TEXT_ON_BLUE)
        self._draw_text("Build your own robot, give it instructions", 90, 183, self.text_font, theme.TEXT_ON_BLUE)
        self._draw_text("and watch it come to life!", 90, 213, self.text_font, theme.TEXT_ON_BLUE)

        # robot images
        robot_rect = self.robot_waving.get_rect()
        robot_rect.x = 1080 - robot_rect.width // 2
        robot_rect.y = 193 - robot_rect.height // 2
        self.home_surface.blit(self.robot_waving, robot_rect)
        robot_rect = self.robot_idea.get_rect()
        robot_rect.x = 865 - robot_rect.width // 2
        robot_rect.y = 245 - robot_rect.height // 2
        self.home_surface.blit(self.robot_idea, robot_rect)
        robot_rect = self.robot_nerdy.get_rect()
        robot_rect.x = 690 - robot_rect.width // 2
        robot_rect.y = 180 - robot_rect.height // 2
        self.home_surface.blit(self.robot_nerdy, robot_rect)

        # page cards
        self._draw_card(self.builder_rect, "Builder", "Choose parts and customize", "your robot.", self.builder_icon)
        self._draw_card(self.programming_rect, "Programming", "Create instructions and decide",
                       "what your robot should do.", self.programming_icon)
        self._draw_card(self.simulation_rect, "Simulation", "Test your robot and watch it",
                       "move through a map.", self.simulation_icon)

        # motto
        motto_text = self.motto_font.render("Your robot, your rules. Build it, code it, test it!", True, theme.PRIMARY)
        motto_x = (self.rect.width - motto_text.get_width()) // 2
        self.home_surface.blit(motto_text, (motto_x, 670))

        # footer
        footer_text = self.footer_font.render("RoboForge 1.0  |  Robot Simulator  |  © 2026", True, theme.TEXT_ON_BEIGE)
        footer_x = (self.rect.width - footer_text.get_width()) // 2
        self.home_surface.blit(footer_text, (footer_x, self.rect.height - 32))

        # settings icon
        pygame.draw.rect(self.home_surface, theme.PANEL_BACKGROUND, self.settings_rect, 0, 12)
        pygame.draw.rect(self.home_surface, theme.BORDER_COLOR, self.settings_rect, 2, 12)
        self.home_surface.blit(self.settings_icon, (self.settings_rect.x + 7, self.settings_rect.y + 7))

    def handle_event(self, event: pygame.event.Event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            pos = (event.pos[0] - self.rect.x, event.pos[1] - self.rect.y)
            if event.button == 1:
                if self.builder_rect.collidepoint(pos):
                    return "Builder"
                elif self.programming_rect.collidepoint(pos):
                    return "Programming"
                elif self.simulation_rect.collidepoint(pos):
                    return "Simulation"
                elif self.settings_rect.collidepoint(pos):
                    return "Settings"
        return None

    def draw(self, surface: pygame.Surface) -> None:
        surface.blit(self.home_surface, self.rect.topleft)

    def _draw_text(self, text, x, y, font, color):
        text_surface = font.render(text, True, color)
        self.home_surface.blit(text_surface, (x, y))

    def _draw_card(self, card_rect, title, line1, line2, icon):
        pygame.draw.rect(self.home_surface, theme.PANEL_BACKGROUND, card_rect, 0, 18)
        pygame.draw.rect(self.home_surface, theme.BORDER_COLOR, card_rect, 3, 18)
        self.home_surface.blit(icon, (card_rect.right - 75, card_rect.y + 25))
        self._draw_text(title, card_rect.x + 25, card_rect.y + 35, self.card_font, theme.PRIMARY)
        self._draw_text(line1, card_rect.x + 25, card_rect.y + 105, self.small_font, theme.TEXT_ON_BEIGE)
        self._draw_text(line2, card_rect.x + 25, card_rect.y + 131, self.small_font, theme.TEXT_ON_BEIGE)
        self._draw_text("Open >", card_rect.x + 25, card_rect.y + 190, self.text_font, theme.PRIMARY)