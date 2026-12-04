import pygame

from roboforge.core.models import RobotConfig
from roboforge.core.physics_engine import FIXED_DT, PhysicsEngine
from roboforge.ui.physics_view import PhysicsView
from roboforge.core.levels import TECH_LAB_LEVEL, CITY_LEVEL, GARDEN_LEVEL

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

def main():
    pygame.init()
    engine = PhysicsEngine(
        RobotConfig(gripper=True),
        level=CITY_LEVEL,
    )
    world_size = engine.get_snapshot()["world_size"]
    window_size = tuple(round(value) for value in world_size)
    display_window = pygame.display.set_mode(window_size)
    view = PhysicsView(display_window.get_rect())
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
                    elif event.key == pygame.K_e:
                        if engine.is_carrying():
                            engine.release()
                        else:
                            engine.try_grab()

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
            view.draw(display_window, engine)
            pygame.display.flip()
    finally:
        pygame.quit()

if __name__ == "__main__":
    main()