import pygame
import math
from roboforge.core.models import RobotConfig
from roboforge.core.physics_engine import FIXED_DT, PhysicsEngine

def read_manual_controls(keys):
    """Return drive and turn commands from held keys"""
    drive = 0
    turn = 0
    if keys[pygame.K_w]:
        drive += 1
    if keys[pygame.K_s]:
        drive -= 1
    if keys[pygame.K_a]:
        turn -= 1
    if keys[pygame.K_d]:
        turn += 1
    return drive, turn

def draw_world(surface, snapshot):
    surface.fill((30, 30, 30))
    if snapshot["goal"] is not None:
        if snapshot["goal_reached"]:
            color = (60, 200, 90)
        else:
            color = (40, 100, 60)
        pygame.draw.polygon(surface, color, snapshot["goal"])

    for wall in snapshot["walls"]:
        pygame.draw.line(
            surface,
            (180, 180, 180),
            wall["start"],
            wall["end"],
        max(1, round(wall["radius"] * 2))
        )

    for vertices in snapshot["obstacles"]:
        pygame.draw.polygon(surface, (160, 100, 60), vertices)

    robot = snapshot["robot"]
    pygame.draw.polygon(surface, (70, 150, 230), robot["vertices"])

    # Show forward direction
    x, y = robot["position"]
    angle = robot["angle"]
    front = (x + 26 * math.cos(angle), y + 26 * math.sin(angle))
    pygame.draw.line(surface, (255, 255, 255), (x, y), front, 3)


def main():
    pygame.init()
    engine = PhysicsEngine(RobotConfig())
    world_size = engine.get_snapshot()["world_size"]
    window_size = tuple(round(value) for value in world_size)
    display_window = pygame.display.set_mode(window_size)
    pygame.display.set_caption("Physics Engine Prototype")
    timer = pygame.time.Clock()
    running = True
    accumulator = 0.0

    try:
        while running:
            elapsed = timer.tick(60) / 1000.0
            accumulator += min(elapsed, 0.1)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r:
                        engine.reset()
                        accumulator = 0.0

            if not running:
                break

            keys = pygame.key.get_pressed()
            drive, turn = read_manual_controls(keys)
            engine.set_controls(drive, turn)

            while accumulator >= FIXED_DT:
                engine.step(FIXED_DT)
                accumulator -= FIXED_DT

            distance = engine.sense_front()
            sensor_text = "clear" if distance is None else f"{distance:.1f}"
            pygame.display.set_caption(f"Physics Prototype | Front: {sensor_text}")
            draw_world(display_window, engine.get_snapshot())
            pygame.display.flip()
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()