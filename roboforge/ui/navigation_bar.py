import pygame

from roboforge.ui import theme


class NavigationBar:
    def __init__(self, rect: pygame.Rect):
        self.rect = rect.copy()
        self.settings_rect = pygame.Rect(self.rect.right - 62, self.rect.y + 13, 48, 46)

        self.image_font = pygame.font.Font(str(theme.FONT_BRAND), 27)
        self.text_font = pygame.font.Font(str(theme.FONT_TITLE), 18)

        # page buttons buttons
        self.home_rect = pygame.Rect(self.rect.x + 295, self.rect.y + 13, 115, 46)
        self.builder_rect = pygame.Rect(self.rect.x + 430, self.rect.y + 13, 135, 46)
        self.programming_rect = pygame.Rect(self.rect.x + 585, self.rect.y + 13, 185, 46)
        self.simulation_rect = pygame.Rect(self.rect.x + 790, self.rect.y + 13, 175, 46)
        self.projects_rect = pygame.Rect(self.rect.x + 985, self.rect.y + 13, 180, 46)

        # load icons
        self.home_image = pygame.image.load(str(theme.GRAPHICS_DIR / "home.png")).convert_alpha()
        self.builder_image = pygame.image.load(str(theme.GRAPHICS_DIR / "builder.png")).convert_alpha()
        self.programming_image = pygame.image.load(str(theme.GRAPHICS_DIR / "programming.png")).convert_alpha()
        self.simulation_image = pygame.image.load(str(theme.GRAPHICS_DIR / "simulation.png")).convert_alpha()
        self.projects_image = pygame.image.load(str(theme.GRAPHICS_DIR / "projects.png")).convert_alpha()
        self.settings_image = pygame.image.load(str(theme.GRAPHICS_DIR / "settings.png")).convert_alpha()

        # resize the icons
        self.home_image = pygame.transform.smoothscale(self.home_image, (26, 26))
        self.builder_image = pygame.transform.smoothscale(self.builder_image, (26, 26))
        self.programming_image = pygame.transform.smoothscale(self.programming_image, (26, 26))
        self.simulation_image = pygame.transform.smoothscale(self.simulation_image, (26, 26))
        self.projects_image = pygame.transform.smoothscale(self.projects_image, (26, 26))
        self.settings_image = pygame.transform.smoothscale(self.settings_image, (36, 36))

        # robot image
        self.robot_image = pygame.image.load(str(theme.GRAPHICS_DIR / "robot_waving.png")).convert_alpha()
        #resize so it fits in 56 x 56 next to thew app name
        scale = min(56 / self.robot_image.get_width(), 56 / self.robot_image.get_height())
        self.robot_image = pygame.transform.smoothscale(self.robot_image, (int(self.robot_image.get_width() * scale),
                                                        int(self.robot_image.get_height() * scale)))

    def handle_event(self, event: pygame.event.Event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if self.settings_rect.collidepoint(event.pos):
                    return "Settings"
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                if self.home_rect.collidepoint(event.pos):
                    return "Home"

                if self.builder_rect.collidepoint(event.pos):
                    return "Builder"

                if self.programming_rect.collidepoint(event.pos):
                    return "Programming"

                if self.simulation_rect.collidepoint(event.pos):
                    return "Simulation"

                if self.projects_rect.collidepoint(event.pos):
                    return "My Projects"
        return None

    def draw(self, surface: pygame.Surface, current_page: str) -> None:

        # background
        pygame.draw.rect(surface, theme.PRIMARY, self.rect)

        pygame.draw.line(surface, theme.SECONDARY,
                         (self.rect.left, self.rect.bottom - 2),
                         (self.rect.right, self.rect.bottom - 2), 2)

        # app name and image
        robot_rect = self.robot_image.get_rect()
        robot_rect.center = (self.rect.x + 43, self.rect.centery)
        surface.blit(self.robot_image, robot_rect)
        text = self.image_font.render("RoboForge", True, theme.TEXT_ON_BLUE)
        surface.blit(text, (self.rect.x + 82, self.rect.y + 18))
        
        # home zone
        if current_page == "Home":
            pygame.draw.rect(surface, theme.SECONDARY, self.home_rect, 0, 10)
            color = theme.TEXT_ON_BEIGE
        else:
            color = theme.TEXT_ON_BLUE

        image_rect = self.home_image.get_rect()
        image_rect.center = (self.home_rect.x + 20, self.home_rect.centery)
        surface.blit(self.home_image, image_rect)

        text = self.text_font.render("Home", True, color)
        surface.blit(text, (self.home_rect.x + 38,
                            self.home_rect.centery - text.get_height() // 2))

        # builder zone
        if current_page == "Builder":
            pygame.draw.rect(surface, theme.SECONDARY, self.builder_rect, 0, 10)
            color = theme.TEXT_ON_BEIGE
        else:
            color = theme.TEXT_ON_BLUE

        image_rect = self.builder_image.get_rect()
        image_rect.center = (self.builder_rect.x + 20, self.builder_rect.centery)
        surface.blit(self.builder_image, image_rect)

        text = self.text_font.render("Builder", True, color)
        surface.blit(text, (self.builder_rect.x + 38,
                            self.builder_rect.centery - text.get_height() // 2))

        # programming zone
        if current_page == "Programming":
            pygame.draw.rect(surface, theme.SECONDARY, self.programming_rect, 0, 10)
            color = theme.TEXT_ON_BEIGE
        else:
            color = theme.TEXT_ON_BLUE

        image_rect = self.programming_image.get_rect()
        image_rect.center = (self.programming_rect.x + 20, self.programming_rect.centery)
        surface.blit(self.programming_image, image_rect)

        text = self.text_font.render("Programming", True, color)
        surface.blit(text, (self.programming_rect.x + 38,
                            self.programming_rect.centery - text.get_height() // 2))

        # simulation zone
        if current_page == "Simulation":
            pygame.draw.rect(surface, theme.SECONDARY, self.simulation_rect, 0, 10)
            color = theme.TEXT_ON_BEIGE
        else:
            color = theme.TEXT_ON_BLUE

        image_rect = self.simulation_image.get_rect()
        image_rect.center = (self.simulation_rect.x + 20, self.simulation_rect.centery)
        surface.blit(self.simulation_image, image_rect)

        text = self.text_font.render("Simulation", True, color)
        surface.blit(text, (self.simulation_rect.x + 38,
                            self.simulation_rect.centery - text.get_height() // 2))

        # my projects zone
        if current_page == "My Projects":
            pygame.draw.rect(surface, theme.SECONDARY, self.projects_rect, 0, 10)
            color = theme.TEXT_ON_BEIGE
        else:
            color = theme.TEXT_ON_BLUE

        image_rect = self.projects_image.get_rect()
        image_rect.center = (self.projects_rect.x + 20, self.projects_rect.centery)
        surface.blit(self.projects_image, image_rect)

        text = self.text_font.render("My Projects", True, color)
        surface.blit(text, (self.projects_rect.x + 38,
                            self.projects_rect.centery - text.get_height() // 2))

        # settings icon
        if self.settings_rect.collidepoint(pygame.mouse.get_pos()):
            pygame.draw.rect(surface, theme.SECONDARY, self.settings_rect, 0, 10)
        image_rect = self.settings_image.get_rect()
        image_rect.center = (self.rect.right - 38, self.rect.centery)
        surface.blit(self.settings_image, image_rect)