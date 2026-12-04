import pygame

from roboforge.core.programming import MAX_BLOCKS


# notification messages
MESSAGES = {
    # builder
    "chassis_locked": ("Chassis is permanent!", "The chassis is the base of your robot.\nIt cannot be removed.", "warning"),
    "component_installed": ("Component installed!", "{component} was installed successfully.", "success"),
    "component_removed": ("Component removed!", "{component} was removed from your robot.", "info"),
    "component_exists": ("Already installed!", "{component} is already installed.\nYou cannot install it twice.", "warning"),
    "component_missing": ("Not installed!", "{component} is not installed yet.\nThere is nothing to remove.", "warning"),
    "drop_outside": ("Invalid drop!", "Drop the component inside Robot Workspace\nto install it.", "warning"),
    "missing_movement": ("Robot cannot move!", "Install both Wheels and Battery in Builder\nbefore running the robot.", "warning"),
    "sensor_missing": ("Sensor missing!", "Your program uses If Obstacle Ahead,\nbut the Front Sensor is not installed.", "warning"),

    # programming
    "program_cleared": ("Program cleared!", "All program blocks were removed.", "info"),
    "block_limit": ("Block limit reached!", "Your program can contain up to {limit} blocks.", "warning"),
    "empty_program": ("No instructions yet!", "Add some blocks in Programming\nbefore pressing Run.", "warning"),

    # simulation
    "mode_programming": ("Programming mode", "The robot will follow your program blocks.", "info"),
    "mode_keyboard": ("Keyboard mode", "Manual control mode selected.", "info"),
    "simulation_error": ("Simulation error!", "{reason}", "error"),
    "goal_reached": ("Goal reached!", "Your robot reached the destination!", "success"),

    # projects
    "project_saved": ("Project saved!", "Robot and program saved to {filename}.\nThe selected map is not saved yet.", "success"),
    "project_loaded": ("Project loaded!", "{filename} was loaded successfully.", "success"),
}


class NotificationManager:
    def __init__(self, popup):
        self.popup = popup
        self.show_info_notifications = True

    def show(self, code, **values):
        title, message, kind = MESSAGES[code]
        if kind == "info" and not self.show_info_notifications:
            return
        self.popup.show(title.format(**values), message.format(**values), kind)

    def builder_event(self, event, builder, config):
        # remember old components
        parts = {
            "Wheels": ("wheels", config.wheels),
            "Battery": ("battery", config.battery),
            "Front Sensor": ("front_sensor", config.front_sensor),
        }
        old_drag = builder.dragged_component
        was_dragging = builder.drag_active

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # click on install or remove
            name = builder.selected_component
            if builder.install_button.rect.collidepoint(event.pos):
                if name == "Chassis":
                    self.show("component_exists", component="Chassis")
                elif name in parts and parts[name][1]:
                    self.show("component_exists", component=name)

            elif builder.remove_button.rect.collidepoint(event.pos):
                if name == "Chassis":
                    self.show("chassis_locked")
                elif name in parts and not parts[name][1]:
                    self.show("component_missing", component=name)

        changed = builder.handle_event(event, config)
        part_changed = False

        for name in parts:
            field, old_value = parts[name]
            new_value = getattr(config, field)

            if new_value != old_value:
                part_changed = True
                if new_value:
                    self.show("component_installed", component=name)
                else:
                    self.show("component_removed", component=name)

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            # invalid drag and drop
            if was_dragging and old_drag is not None and not part_changed:
                if not builder.workspace_panel.rect.collidepoint(event.pos):
                    self.show("drop_outside")
                elif old_drag in parts and parts[old_drag][1]:
                    self.show("component_exists", component=old_drag)

        return changed

    def programming_event(self, event, view, program):
        # check program limit
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if len(program) >= MAX_BLOCKS and not view.locked:
                for op, button in view.palette.items():
                    if view.selected_category == "Movement" and op == "IF_OBSTACLE":
                        continue
                    if view.selected_category == "Sensors" and op != "IF_OBSTACLE":
                        continue
                    if view.selected_category == "Control":
                        continue

                    if button.rect.collidepoint(event.pos):
                        self.show("block_limit", limit=MAX_BLOCKS)
                        break

        old_length = len(program)
        changed = view.handle_event(event, program)

        if old_length > 0 and len(program) == 0:
            if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                if view.clear_button.rect.collidepoint(event.pos):
                    self.show("program_cleared")

        return changed

    def simulation_event(self, event, view, program, config=None, engine_ready=False, playing=False):
        action = view.handle_event(event, engine_ready, playing)

        if action == "Mode changed":
            if view.control_mode == "Keyboard":
                self.show("mode_keyboard")
            else:
                self.show("mode_programming")

        elif action == "Run" and view.control_mode == "Programming":
            # validate only when running the program
            if len(program) == 0:
                self.show("empty_program")
                return None

            if config is not None:
                if not config.wheels or not config.battery:
                    self.show("missing_movement")
                    return None

                for block in program:
                    if block["op"] == "IF_OBSTACLE" and not config.front_sensor:
                        self.show("sensor_missing")
                        return None

        return action