import pygame
import pymunk
from pymunk import pygame_util

FIXED_DT = 1.0 / 120.0
ROBOT_SIZE = (52.0, 32.0)
ROBOT_MASS = 2.0
MOTOR_FORCE = 800.0
TURN_TORQUE = 3500.0
SPACE_DAMPING = 0.05

def create_world():
    space = pymunk.Space()
    space.gravity = (0.0, 0.0)
    space.damping = SPACE_DAMPING
    moment = pymunk.moment_for_box(ROBOT_MASS, ROBOT_SIZE)
    robot_body = pymunk.Body(ROBOT_MASS, moment)
    robot_body.position = 140, 270
    collision_box = pymunk.Poly.create_box(robot_body, ROBOT_SIZE)
    collision_box.friction = 0.7
    space.add(robot_body, collision_box)
    wall_shape = pymunk.Segment(space.static_body, (600, 100), (600, 400), 5)
    wall_shape.friction = 0.7
    wall_shape.elasticity = 0.0
    space.add(wall_shape)
    top = pymunk.Segment(space.static_body, (5, 5), (895, 5), 5)
    top.friction = 0.7
    top.elasticity = 0.0
    space.add(top)
    bottom = pymunk.Segment(space.static_body, (5, 535), (895, 535), 5)
    bottom.friction = 0.7
    bottom.elasticity = 0.0
    space.add(bottom)
    left = pymunk.Segment(space.static_body, (5, 5), (5, 535), 5)
    left.friction = 0.7
    left.elasticity = 0.0
    space.add(left)
    right = pymunk.Segment(space.static_body, (895, 5), (895, 535), 5)
    right.friction = 0.7
    right.elasticity = 0.0
    space.add(right)
    obstacle = pymunk.Body(body_type=pymunk.Body.STATIC)
    obstacle.position = 380, 200
    obstacle_collision_box = pymunk.Poly.create_box(obstacle, (80, 60))
    obstacle_collision_box.friction = 0.7
    obstacle_collision_box.elasticity = 0.0
    space.add(obstacle, obstacle_collision_box)
    return space, robot_body

def read_manual_controls(keys):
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

def apply_controls(robot_body, drive, turn):
    robot_body.torque = TURN_TORQUE * turn
    robot_body.apply_force_at_local_point((drive * MOTOR_FORCE, 0), (0, 0))

def draw_world(surface, space):
    surface.fill((30, 30, 30))
    draw_options = pygame_util.DrawOptions(surface)
    space.debug_draw(draw_options)

def main():
    pygame.init()
    display_window = pygame.display.set_mode((900, 540))
    pygame.display.set_caption("Physics Prototype")
    space, robot_body = create_world()
    timer = pygame.time.Clock()
    running = True
    accumulator = 0.0
    while running:
        elapsed = timer.tick(60) / 1000.0
        accumulator += min(elapsed, 0.1)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        keys = pygame.key.get_pressed()
        drive, turn = read_manual_controls(keys)
        while accumulator >= FIXED_DT:
            apply_controls(robot_body, drive, turn)
            space.step(FIXED_DT)
            accumulator -= FIXED_DT
        draw_world(display_window, space)
        pygame.display.flip()
    pygame.quit()

if __name__ == "__main__":
    main()