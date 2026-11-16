import pygame
from roboforge.ui import theme
from roboforge.ui.widgets import Panel

pygame.init()

screen = pygame.display.set_mode((1280, 800))
pygame.display.set_caption("RoboForge - UI Preview")
clock = pygame.time.Clock()

components = Panel(pygame.Rect(20, 80, 240, 680), "COMPONENTS")
workspace = Panel(pygame.Rect(280, 80, 700, 680), "ROBOT WORKSPACE")
properties_panel = Panel(pygame.Rect(1000, 80, 260, 680), "PROPERTIES")

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    screen.fill(theme.BACKGROUND)
    components.draw(screen)
    workspace.draw(screen)
    properties_panel.draw(screen)
    pygame.display.flip()
    clock.tick(60)

pygame.quit()