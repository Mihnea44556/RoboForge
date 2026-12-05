import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
from roboforge.core.models import RobotConfig
from roboforge.ui.builder_view import BuilderView

def create_builder():
    pygame.init()
    pygame.display.set_mode((1280, 800))

    builder = BuilderView(pygame.Rect(0, 0, 1280, 800))

    config = RobotConfig(
        name="Scout-01",
        wheels=True,
        battery=True,
        front_sensor=True,
        motor_power=1.0
    )

    return builder, config

def test_motor_power_minimum():
    builder, config = create_builder()

    changed = builder._change_motor_power(builder.motor_slider_rect.left, config)

    assert config.motor_power == 0.5
    assert changed == True

def test_motor_power_maximum():
    builder, config = create_builder()

    changed = builder._change_motor_power(builder.motor_slider_rect.right, config)

    assert config.motor_power == 1.5
    assert changed == True

def test_select_battery():
    builder, config = create_builder()

    chassis_rect, left_wheel_rect, right_wheel_rect, battery_rect, sensor_rect, _ = builder._get_robot_rects()

    event = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                              {"button": 1, "pos": battery_rect.center})

    changed = builder.handle_event(event, config)

    assert builder.selected_component == "Battery"
    assert config.battery == True
    assert changed == False

def test_select_sensor():
    builder, config = create_builder()

    chassis_rect, left_wheel_rect, right_wheel_rect, battery_rect, sensor_rect, _ = builder._get_robot_rects()

    event = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                              {"button": 1, "pos": sensor_rect.center})

    changed = builder.handle_event(event, config)

    assert builder.selected_component == "Front Sensor"
    assert changed == False

def test_select_wheels():
    builder, config = create_builder()

    chassis_rect, left_wheel_rect, right_wheel_rect, battery_rect, sensor_rect, _ = builder._get_robot_rects()

    event = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                              {"button": 1, "pos": left_wheel_rect.center})

    changed = builder.handle_event(event, config)

    assert builder.selected_component == "Wheels"
    assert changed == False

def test_battery_not_installed():
    builder, config = create_builder()

    config.battery = False

    chassis_rect, left_wheel_rect, right_wheel_rect, battery_rect, sensor_rect, _ = builder._get_robot_rects()

    event = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                              {"button": 1, "pos": battery_rect.center})

    builder.handle_event(event, config)

    assert builder.selected_component == "Chassis"
    assert config.battery == False