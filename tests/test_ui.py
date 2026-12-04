import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
from types import SimpleNamespace
from roboforge.ui import theme
from roboforge.ui.builder_view import BuilderView
from roboforge.ui.simulation_view import SimulationView
from roboforge.ui.notification_manager import NotificationManager


class FakePopup:
    def __init__(self):
        self.messages = []

    def show(self, title, message, kind):
        self.messages.append((title, message, kind))


def create_builder():
    pygame.init()
    pygame.display.set_mode((1280, 800))

    builder = BuilderView(pygame.Rect(0, 0, 1280, 800))

    config = SimpleNamespace(
        name="Scout-01",
        wheels=True,
        battery=True,
        front_sensor=True,
        gripper=False,
        motor_power=1.0
    )

    return builder, config


def create_simulation():
    pygame.init()
    pygame.display.set_mode((1280, 800))

    simulation = SimulationView(pygame.Rect(0, theme.NAV_HEIGHT,
                                           1280, 800 - theme.NAV_HEIGHT))

    return simulation


def create_manager():
    popup = FakePopup()
    manager = NotificationManager(popup)

    return manager, popup


def click_builder_button(builder, config, position):
    down = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                             {"button": 1, "pos": position})

    up = pygame.event.Event(pygame.MOUSEBUTTONUP,
                           {"button": 1, "pos": position})

    builder.handle_event(down, config)
    return builder.handle_event(up, config)


def click_simulation_button(simulation, position, engine_ready=False, playing=False):
    down = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                             {"button": 1, "pos": position})

    up = pygame.event.Event(pygame.MOUSEBUTTONUP,
                           {"button": 1, "pos": position})

    simulation.handle_event(down, engine_ready, playing)
    return simulation.handle_event(up, engine_ready, playing)


# builder - motor power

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


def test_motor_power_below_minimum():
    builder, config = create_builder()

    changed = builder._change_motor_power(builder.motor_slider_rect.left - 100, config)

    assert config.motor_power == 0.5
    assert changed == True


def test_motor_power_above_maximum():
    builder, config = create_builder()

    changed = builder._change_motor_power(builder.motor_slider_rect.right + 100, config)

    assert config.motor_power == 1.5
    assert changed == True


def test_motor_power_unchanged():
    builder, config = create_builder()

    position = builder.motor_slider_rect.left + builder.motor_slider_rect.width // 2

    changed = builder._change_motor_power(position, config)

    assert config.motor_power == 1.0
    assert changed == False


# builder - selection

def test_select_battery():
    builder, config = create_builder()

    chassis_rect, left_wheel_rect, right_wheel_rect, battery_rect, sensor_rect, gripper_rect = builder._get_robot_rects()

    event = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                              {"button": 1, "pos": battery_rect.center})

    changed = builder.handle_event(event, config)

    assert builder.selected_component == "Battery"
    assert config.battery == True
    assert changed == False


def test_select_sensor():
    builder, config = create_builder()

    chassis_rect, left_wheel_rect, right_wheel_rect, battery_rect, sensor_rect, gripper_rect = builder._get_robot_rects()

    event = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                              {"button": 1, "pos": sensor_rect.center})

    changed = builder.handle_event(event, config)

    assert builder.selected_component == "Front Sensor"
    assert changed == False


def test_select_wheels():
    builder, config = create_builder()

    chassis_rect, left_wheel_rect, right_wheel_rect, battery_rect, sensor_rect, gripper_rect = builder._get_robot_rects()

    event = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                              {"button": 1, "pos": left_wheel_rect.center})

    changed = builder.handle_event(event, config)

    assert builder.selected_component == "Wheels"
    assert changed == False


def test_battery_not_installed():
    builder, config = create_builder()

    config.battery = False

    chassis_rect, left_wheel_rect, right_wheel_rect, battery_rect, sensor_rect, gripper_rect = builder._get_robot_rects()

    event = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                              {"button": 1, "pos": battery_rect.center})

    builder.handle_event(event, config)

    assert builder.selected_component == "Chassis"
    assert config.battery == False


# builder - install and remove

def test_install_battery():
    builder, config = create_builder()

    config.battery = False
    builder.selected_component = "Battery"

    changed = click_builder_button(builder, config, builder.install_button.rect.center)

    assert config.battery == True
    assert changed == True


def test_remove_battery():
    builder, config = create_builder()

    builder.selected_component = "Battery"

    changed = click_builder_button(builder, config, builder.remove_button.rect.center)

    assert config.battery == False
    assert changed == True


def test_cannot_install_battery_twice():
    builder, config = create_builder()

    builder.selected_component = "Battery"

    changed = click_builder_button(builder, config, builder.install_button.rect.center)

    assert config.battery == True
    assert changed == False


def test_chassis_cannot_be_removed():
    builder, config = create_builder()

    builder.selected_component = "Chassis"

    changed = click_builder_button(builder, config, builder.remove_button.rect.center)

    assert builder.selected_component == "Chassis"
    assert changed == False


# builder - gripper

def test_select_gripper_card():
    builder, config = create_builder()

    event = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                              {"button": 1, "pos": builder.gripper_card.rect.center})

    changed = builder.handle_event(event, config)

    assert builder.selected_component == "Gripper"
    assert changed == False


def test_install_gripper():
    builder, config = create_builder()

    builder.selected_component = "Gripper"

    changed = click_builder_button(builder, config, builder.install_button.rect.center)

    assert config.gripper == True
    assert changed == True


def test_remove_gripper():
    builder, config = create_builder()

    config.gripper = True
    builder.selected_component = "Gripper"

    changed = click_builder_button(builder, config, builder.remove_button.rect.center)

    assert config.gripper == False
    assert changed == True


def test_cannot_install_gripper_twice():
    builder, config = create_builder()

    config.gripper = True
    builder.selected_component = "Gripper"

    changed = click_builder_button(builder, config, builder.install_button.rect.center)

    assert config.gripper == True
    assert changed == False


def test_cannot_remove_missing_gripper():
    builder, config = create_builder()

    builder.selected_component = "Gripper"

    changed = click_builder_button(builder, config, builder.remove_button.rect.center)

    assert config.gripper == False
    assert changed == False


def test_select_gripper_on_robot():
    builder, config = create_builder()

    config.gripper = True

    chassis_rect, left_wheel_rect, right_wheel_rect, battery_rect, sensor_rect, gripper_rect = builder._get_robot_rects()

    event = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                              {"button": 1, "pos": gripper_rect.center})

    changed = builder.handle_event(event, config)

    assert builder.selected_component == "Gripper"
    assert changed == False


def test_gripper_position():
    builder, config = create_builder()

    chassis_rect, left_wheel_rect, right_wheel_rect, battery_rect, sensor_rect, gripper_rect = builder._get_robot_rects()

    assert gripper_rect.centerx == chassis_rect.centerx
    assert gripper_rect.centery < sensor_rect.centery
    assert gripper_rect.width > sensor_rect.width


def test_gripper_drag_and_drop():
    builder, config = create_builder()

    start = builder.gripper_card.rect.center
    destination = builder.workspace_panel.rect.center

    down = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                             {"button": 1, "pos": start})

    motion = pygame.event.Event(pygame.MOUSEMOTION,
                               {"pos": destination, "buttons": (1, 0, 0)})

    up = pygame.event.Event(pygame.MOUSEBUTTONUP,
                           {"button": 1, "pos": destination})

    builder.handle_event(down, config)
    builder.handle_event(motion, config)
    changed = builder.handle_event(up, config)

    assert config.gripper == True
    assert changed == True
    assert builder.drag_active == False
    assert builder.dragged_component == None


def test_gripper_drop_outside_workspace():
    builder, config = create_builder()

    start = builder.gripper_card.rect.center
    destination = (0, 0)

    down = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                             {"button": 1, "pos": start})

    motion = pygame.event.Event(pygame.MOUSEMOTION,
                               {"pos": destination, "buttons": (1, 0, 0)})

    up = pygame.event.Event(pygame.MOUSEBUTTONUP,
                           {"button": 1, "pos": destination})

    builder.handle_event(down, config)
    builder.handle_event(motion, config)
    changed = builder.handle_event(up, config)

    assert config.gripper == False
    assert changed == False
    assert builder.drag_active == False
    assert builder.dragged_component == None


def test_gripper_card_has_image():
    builder, config = create_builder()

    assert builder.gripper_card.image != None


# builder - component info

def test_component_info_popup():
    builder, config = create_builder()

    builder.selected_component = "Gripper"

    changed = click_builder_button(builder, config, builder.info_button.rect.center)

    assert builder.popup.is_open == True
    assert changed == False

    event = pygame.event.Event(pygame.KEYDOWN,
                              {"key": pygame.K_ESCAPE})

    builder.handle_event(event, config)

    assert builder.popup.is_open == False


# simulation - maps

def test_default_map():
    simulation = create_simulation()

    assert simulation.selected_map == "default"


def test_select_city_map():
    simulation = create_simulation()

    event = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                              {"button": 1, "pos": simulation.cards[simulation.map_ids.index("city")].center})

    action = simulation.handle_event(event)

    assert simulation.selected_map == "city"
    assert action == "Map changed"


def test_select_tech_lab_map():
    simulation = create_simulation()

    event = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                              {"button": 1, "pos": simulation.cards[simulation.map_ids.index("tech_lab")].center})

    action = simulation.handle_event(event)

    assert simulation.selected_map == "tech_lab"
    assert action == "Map changed"


def test_select_same_map():
    simulation = create_simulation()

    event = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                              {"button": 1, "pos": simulation.cards[0].center})

    action = simulation.handle_event(event)

    assert simulation.selected_map == "default"
    assert action == None


def test_world_dimensions():
    simulation = create_simulation()

    assert simulation.world_rect.width == 900
    assert simulation.world_rect.height == 580


# simulation - control mode

def test_default_control_mode():
    simulation = create_simulation()

    assert simulation.control_mode == "Programming"


def test_select_keyboard_mode():
    simulation = create_simulation()

    position = simulation.mode_buttons["Keyboard"].rect.center

    action = click_simulation_button(simulation, position)

    assert simulation.control_mode == "Keyboard"
    assert action == "Mode changed"


def test_select_programming_mode():
    simulation = create_simulation()

    simulation.control_mode = "Keyboard"
    position = simulation.mode_buttons["Programming"].rect.center

    action = click_simulation_button(simulation, position)

    assert simulation.control_mode == "Programming"
    assert action == "Mode changed"


def test_cannot_change_mode_while_playing():
    simulation = create_simulation()

    position = simulation.mode_buttons["Keyboard"].rect.center

    action = click_simulation_button(simulation, position, True, True)

    assert simulation.control_mode == "Programming"
    assert action == None


# simulation - buttons

def test_run_without_engine():
    simulation = create_simulation()

    position = simulation.buttons["Run"].rect.center

    action = click_simulation_button(simulation, position)

    assert action == None


def test_run_with_engine_ready():
    simulation = create_simulation()

    position = simulation.buttons["Run"].rect.center

    action = click_simulation_button(simulation, position, True, False)

    assert action == "Run"


def test_run_disabled_in_keyboard_mode():
    simulation = create_simulation()

    simulation.control_mode = "Keyboard"
    position = simulation.buttons["Run"].rect.center

    action = click_simulation_button(simulation, position, True, False)

    assert action == None


def test_reset_in_keyboard_mode():
    simulation = create_simulation()

    simulation.control_mode = "Keyboard"
    position = simulation.buttons["Reset"].rect.center

    action = click_simulation_button(simulation, position, True, False)

    assert action == "Reset"


def test_save_project_button():
    simulation = create_simulation()

    position = simulation.save_button.rect.center

    action = click_simulation_button(simulation, position)

    assert action == "Save project"


# notifications - builder

def test_component_already_installed_notification():
    manager, popup = create_manager()
    builder, config = create_builder()

    builder.selected_component = "Battery"

    event = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                              {"button": 1, "pos": builder.install_button.rect.center})

    manager.builder_event(event, builder, config)

    assert popup.messages[-1][0] == "Already installed!"
    assert popup.messages[-1][2] == "warning"
    assert config.battery == True


def test_component_missing_notification():
    manager, popup = create_manager()
    builder, config = create_builder()

    config.battery = False
    builder.selected_component = "Battery"

    event = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                              {"button": 1, "pos": builder.remove_button.rect.center})

    manager.builder_event(event, builder, config)

    assert popup.messages[-1][0] == "Not installed!"
    assert config.battery == False


def test_chassis_locked_notification():
    manager, popup = create_manager()
    builder, config = create_builder()

    builder.selected_component = "Chassis"

    event = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                              {"button": 1, "pos": builder.remove_button.rect.center})

    manager.builder_event(event, builder, config)

    assert popup.messages[-1][0] == "Chassis is permanent!"
    assert popup.messages[-1][2] == "warning"


# notifications - simulation

def test_map_selection_has_no_notification():
    manager, popup = create_manager()
    simulation = create_simulation()

    event = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                              {"button": 1, "pos": simulation.cards[1].center})

    action = manager.simulation_event(event, simulation, [])

    assert action == "Map changed"
    assert popup.messages == []


def test_keyboard_mode_without_program():
    manager, popup = create_manager()
    simulation = create_simulation()

    position = simulation.mode_buttons["Keyboard"].rect.center

    down = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                             {"button": 1, "pos": position})

    up = pygame.event.Event(pygame.MOUSEBUTTONUP,
                           {"button": 1, "pos": position})

    manager.simulation_event(down, simulation, [])
    action = manager.simulation_event(up, simulation, [])

    assert simulation.control_mode == "Keyboard"
    assert action == "Mode changed"
    assert popup.messages[-1][0] == "Keyboard mode"
    assert len(popup.messages) == 1


def test_empty_program_notification():
    manager, popup = create_manager()
    simulation = create_simulation()

    position = simulation.buttons["Run"].rect.center

    down = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                             {"button": 1, "pos": position})

    up = pygame.event.Event(pygame.MOUSEBUTTONUP,
                           {"button": 1, "pos": position})

    manager.simulation_event(down, simulation, [], engine_ready=True)
    action = manager.simulation_event(up, simulation, [], engine_ready=True)

    assert action == None
    assert popup.messages[-1][0] == "No instructions yet!"
    assert popup.messages[-1][2] == "warning"


def test_missing_wheels_notification():
    manager, popup = create_manager()
    simulation = create_simulation()

    config = SimpleNamespace(
        wheels=False,
        battery=True,
        front_sensor=True
    )

    program = [{"op": "DRIVE"}]
    position = simulation.buttons["Run"].rect.center

    down = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                             {"button": 1, "pos": position})

    up = pygame.event.Event(pygame.MOUSEBUTTONUP,
                           {"button": 1, "pos": position})

    manager.simulation_event(down, simulation, program, config, True)
    action = manager.simulation_event(up, simulation, program, config, True)

    assert action == None
    assert popup.messages[-1][0] == "Robot cannot move!"


def test_missing_sensor_notification():
    manager, popup = create_manager()
    simulation = create_simulation()

    config = SimpleNamespace(
        wheels=True,
        battery=True,
        front_sensor=False
    )

    program = [{"op": "IF_OBSTACLE"}]
    position = simulation.buttons["Run"].rect.center

    down = pygame.event.Event(pygame.MOUSEBUTTONDOWN,
                             {"button": 1, "pos": position})

    up = pygame.event.Event(pygame.MOUSEBUTTONUP,
                           {"button": 1, "pos": position})

    manager.simulation_event(down, simulation, program, config, True)
    action = manager.simulation_event(up, simulation, program, config, True)

    assert action == None
    assert popup.messages[-1][0] == "Sensor missing!"


def test_goal_reached_notification():
    manager, popup = create_manager()

    manager.show("goal_reached")

    assert popup.messages[-1][0] == "Goal reached!"
    assert popup.messages[-1][2] == "success"