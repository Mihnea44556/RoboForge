import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest

from roboforge.app import DEMO_PATH, FIXED_DT, RoboForgeApp
from roboforge.core.physics_engine import PhysicsEngine
from roboforge.core.programming import State
from roboforge.core.storage import load_project
from roboforge.core.models import RobotConfig


DRIVE = {"op": "DRIVE", "power": 1, "duration": 0.1}


@pytest.fixture
def startup_app(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "roboforge.app.PROJECT_DIRECTORY",
        tmp_path / "projects"
    )
    monkeypatch.setattr(
        "roboforge.ui.settings_popup.SettingsPopup._load_settings",
        lambda self: None
    )

    instance = RoboForgeApp()
    instance.settings.settings_path = tmp_path / "settings.json"

    try:
        yield instance
    finally:
        pygame.quit()


@pytest.fixture
def app(startup_app):
    """Provide an explicitly equipped robot on a deterministic test map"""
    startup_app.config = RobotConfig(
        wheels=True,
        battery=True,
        front_sensor=True
    )
    startup_app.select_map("default")
    startup_app.saved_project = startup_app._project_content()
    return startup_app


def test_step_stops_at_conditional_boundary(app):
    app.program = [
        {"op": "IF_OBSTACLE", "distance": 90, "then": dict(DRIVE, op="TURN_LEFT"), "else": DRIVE},
        DRIVE,
    ]
    app.playback("Step")
    for _ in range(6):
        app.advance(2 * FIXED_DT)
    assert app.runner.index == 1
    assert app.runner.state == State.PAUSED
    position = app.engine.get_snapshot()["robot"]["position"]
    assert position[0] > 140
    app.advance(1)
    assert app.engine.get_snapshot()["robot"]["position"] == position
    app.playback("Run")
    app.advance(1)
    assert app.runner.state == State.COMPLETED
    app.playback("Reset")
    assert app.engine.get_snapshot()["robot"]["position"] == (140, 270)
    assert app.runner.state == State.IDLE


def test_builder_configuration_reaches_physics(app):
    app.page = "Builder"
    click(app, app.builder.wheels_card.rect)
    click(app, app.builder.remove_button.rect)

    assert app.config.wheels is False
    assert app.engine.get_snapshot()["config"]["wheels"] is False

    position = app.engine.get_snapshot()["robot"]["position"]
    app.program = [DRIVE]
    app.playback("Run")
    app.advance(FIXED_DT)

    assert app.runner.state == State.IDLE
    assert app.engine.get_snapshot()["robot"]["position"] == position
    assert app.notification.is_open
    assert app.notification.panel.title == "Wheels missing!"


def test_navigation_and_demo_render(app):
    app.config, app.program = load_project(DEMO_PATH)
    app.reset_simulation()
    for page, target in [
        ("Programming", app.nav.programming_rect),
        ("Simulation", app.nav.simulation_rect),
        ("My Projects", app.nav.projects_rect),
        ("Home", app.nav.home_rect),
        ("Builder", app.nav.builder_rect),
    ]:
        app.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=target.center))
        assert app.page == page
        app.draw()


def click(app, rect):
    for event_type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
        app.handle_event(pygame.event.Event(event_type, button=1, pos=rect.center))


def test_editor_adds_edits_reorders_and_locks_blocks(app):
    app.page = "Programming"
    click(app, app.editor.palette["DRIVE"].rect)
    click(app, app.editor.palette["IF_OBSTACLE"].rect)
    click(app, app.editor.properties["power-"].rect)
    assert app.program[1]["then"]["power"] == 0.75
    click(app, app.editor.sequence["up"].rect)
    assert [block["op"] for block in app.program] == ["IF_OBSTACLE", "DRIVE"]
    app.playback("Run")
    click(app, app.editor.sequence["delete"].rect)
    assert len(app.program) == 2
    app.playback("Pause")
    click(app, app.editor.sequence["delete"].rect)
    assert app.program == [{"op": "DRIVE", "power": 0.8, "duration": 1.0}]
    assert app.runner.state == State.IDLE


def test_sensor_hits_crate_and_goal_stops_playback(app):
    level = {
        "size": (400, 300),
        "robot_start": (100, 150),
        "obstacles": (),
        "crates": ({"id": "test", "position": (190, 150), "size": (40, 40), "mass": 3, "angle": 0},),
        "goal": ((100, 150), (30, 30)),
    }
    app.engine = PhysicsEngine(app.config, level)
    assert app.engine.sense_front(90) == pytest.approx(44)
    assert app.engine.sense_front(30) is None

    app.program = [DRIVE]
    app.playback("Run")
    app.advance(2 * FIXED_DT)
    assert app.goal
    assert app.runner.state == State.PAUSED
    assert app.runner.elapsed == pytest.approx(FIXED_DT)


def test_builder_gripper_reaches_engine(app):
    app.page = "Builder"
    click(app, app.builder.gripper_card.rect)
    click(app, app.builder.install_button.rect)
    assert app.config.gripper
    assert app.engine.get_snapshot()["config"]["gripper"]
    app.notification.is_open = False
    click(app, app.builder.remove_button.rect)
    assert not app.config.gripper
    assert not app.engine.get_snapshot()["config"]["gripper"]


def test_drag_block_and_open_simulation(app):
    app.page = "Programming"
    start = app.editor.palette["DRIVE"].rect.center
    target = app.editor.rows[0].center
    app.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=start))
    app.handle_event(pygame.event.Event(pygame.MOUSEMOTION, pos=target))
    app.handle_event(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=target))
    assert app.program[0]["op"] == "DRIVE"
    click(app, app.editor.test_button.rect)
    assert app.page == "Simulation"


@pytest.mark.parametrize("level_id", ["garden", "city", "tech_lab"])
def test_select_render_and_restore_map(app, level_id):
    from roboforge.core.levels import LEVELS

    app.page = "Simulation"
    click(app, app.simulation.cards[app.simulation.map_ids.index(level_id)])
    snapshot = app.engine.get_snapshot()
    assert app.level_id == level_id
    assert snapshot["world_size"] == LEVELS[level_id]["size"]
    assert snapshot["background"] == LEVELS[level_id]["background"]
    assert len(snapshot["crates"]) == 4
    app.draw()

    app.config.gripper = True
    click(app, app.simulation.save_button.rect)
    app.projects_view.input_text = "Map test"
    app.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    project_id = app.projects_view.active_id
    app.select_map("default")
    app._project_action(("open", project_id))
    click(app, app.unsaved_buttons["Discard"].rect)
    assert app.level_id == level_id
    assert app.simulation.selected_map == level_id
    assert app.engine.get_snapshot()["config"]["gripper"]
    app.playback("Reset")
    assert app.engine.get_snapshot()["robot"]["position"] == LEVELS[level_id]["robot_start"]


def test_keyboard_mode_grabs_drives_and_releases(app, monkeypatch):
    app.page = "Simulation"
    app.config.gripper = True
    level = {
        "size": (400, 300),
        "robot_start": (100, 150),
        "obstacles": (),
        "crates": ({"id": "test", "position": (165, 150), "size": (40, 40), "mass": 3, "angle": 0},),
    }
    app.engine = PhysicsEngine(app.config, level)
    click(app, app.simulation.mode_buttons["Keyboard"].rect)
    assert app.simulation.control_mode == "Keyboard"
    grab = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_e)
    app.handle_event(grab)
    assert app.engine.get_snapshot()["held_crate_id"] == "test"

    keys = {key: key == pygame.K_w for key in (
        pygame.K_w, pygame.K_a, pygame.K_s, pygame.K_d,
        pygame.K_UP, pygame.K_LEFT, pygame.K_DOWN, pygame.K_RIGHT,
    )}
    monkeypatch.setattr(pygame.key, "get_pressed", lambda: keys)
    monkeypatch.setattr(pygame.key, "get_focused", lambda: True)
    app.advance(6 * FIXED_DT)
    position = app.engine.get_snapshot()["robot"]["position"]
    assert position[0] > 100
    assert app.runner.state == State.IDLE
    app.handle_event(grab)
    assert not app.engine.is_carrying()

    click(app, app.simulation.mode_buttons["Programming"].rect)
    app.advance(6 * FIXED_DT)
    assert app.engine.get_snapshot()["robot"]["position"] == position


@pytest.mark.parametrize("action", ["Run", "Step"])
def test_missing_sensor_blocks_program_before_execution(app, action):
    app.config.front_sensor = False
    app.program = [
        DRIVE,
        {
            "op": "IF_OBSTACLE",
            "distance": 90,
            "then": DRIVE,
            "else": DRIVE
        }
    ]
    app.engine.reset(app.config)
    position = app.engine.get_snapshot()["robot"]["position"]

    app.playback(action)
    app.advance(12 * FIXED_DT)

    assert app.runner.state == State.IDLE
    assert app.runner.index == 0
    assert app.engine.get_snapshot()["robot"]["position"] == position
    assert app.notification.is_open
    assert app.notification.panel.title == "Sensor missing!"


def test_programmed_interactions_step_and_reset(app):
    app.config.gripper = True
    level = {
        "size": (400, 300),
        "robot_start": (100, 150),
        "obstacles": (),
        "crates": ({"id": "test", "position": (165, 150), "size": (40, 40), "mass": 3, "angle": 0},),
    }
    app.engine = PhysicsEngine(app.config, level)
    app.program = [{"op": "GRAB"}, {"op": "RELEASE"}, {"op": "GRAB"}]
    app.playback("Step")
    app.advance(6 * FIXED_DT)
    assert app.engine.is_carrying() and app.runner.state == State.PAUSED
    assert app.runner.index == 1
    app.playback("Step")
    app.advance(6 * FIXED_DT)
    assert not app.engine.is_carrying() and app.runner.index == 2
    app.playback("Run")
    app.advance(6 * FIXED_DT)
    assert app.engine.is_carrying() and app.runner.state == State.COMPLETED
    app.playback("Reset")
    assert not app.engine.is_carrying() and app.runner.index == 0


def test_gripper_palette_has_no_movement_settings(app):
    app.page = "Programming"
    app.config.gripper = True
    app.engine.reset(app.config)
    click(app, app.editor.gripper_rect)
    click(app, app.editor.palette["GRAB"].rect)
    assert app.program == [{"op": "GRAB"}]
    click(app, app.editor.properties["power+"].rect)
    assert app.program == [{"op": "GRAB"}]
    app.draw()


def test_unsaved_project_choices_and_delete(app):
    app.page = "My Projects"
    app.program = [{"op": "GRAB"}, {"op": "RELEASE"}]
    app._project_action(("new", "Second"))
    click(app, app.unsaved_buttons["Cancel"].rect)
    assert len(app.program) == 2 and app.projects == []
    app._project_action(("new", "Second"))
    click(app, app.unsaved_buttons["Save"].rect)
    assert app.projects_view.popup.is_open
    app.projects_view.input_text = "First"
    app.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    assert app.projects_view.current_name == "Second"
    first_id = next(item["id"] for item in app.projects if item["name"] == "First")
    app._project_action(("open", first_id))
    assert app.program == [{"op": "GRAB"}, {"op": "RELEASE"}]
    app._project_action(("rename", first_id, "Renamed"))
    assert app.projects_view.current_name == "Renamed"
    assert app.projects_view.active_id == first_id
    app.notification.is_open = False
    click(app, app.projects_view.delete_button.rect)
    assert app.projects_view.popup.is_open
    assert app.library.open(first_id)[0] == "Renamed"
    click(app, app.projects_view.confirm_button.rect)
    assert all(item["id"] != first_id for item in app.projects)
    assert len(app.program) == 2


def test_settings_apply_in_app(app, tmp_path):
    app.settings.settings_path = tmp_path / "settings.json"
    app._project_action(("new", "Zulu"))
    app._project_action(("new", "Alpha"))
    app.settings.show()
    click(app, app.settings.name_button.rect)
    click(app, app.settings.fps_button.rect)
    click(app, app.settings.info_button.rect)
    assert [item["name"] for item in app.projects] == ["Alpha", "Zulu"]
    assert app.settings.values["show_fps"]
    app.notices.show("mode_keyboard")
    assert not app.notification.is_open
    app.notices.show("empty_program")
    assert app.notification.is_open
    assert app.settings.settings_path.exists()

def test_real_startup_uses_garden_and_only_chassis(startup_app):
    app = startup_app

    assert app.level_id == "garden"
    assert app.simulation.selected_map == "garden"
    assert app.simulation.map_ids == ["garden", "city", "tech_lab"]
    assert app.config.wheels is False
    assert app.config.battery is False
    assert app.config.front_sensor is False
    assert app.config.gripper is False
    assert app.engine.get_snapshot()["config"]["wheels"] is False


@pytest.mark.parametrize(
    "component,op,title",
    [
        ("wheels", "DRIVE", "Wheels missing!"),
        ("battery", "DRIVE", "Battery missing!"),
        ("front_sensor", "IF_OBSTACLE", "Sensor missing!"),
        ("gripper", "GRAB", "Gripper missing!"),
        ("gripper", "RELEASE", "Gripper missing!"),
        ("battery", "GRAB", "Battery missing!")
    ]
)
@pytest.mark.parametrize("drag", [False, True])
def test_palette_rejects_missing_components(app, component, op, title, drag):
    app.page = "Programming"
    app.config.gripper = True
    setattr(app.config, component, False)

    start = app.editor.palette[op].rect.center
    target = app.editor.rows[0].center

    if drag:
        app.handle_event(
            pygame.event.Event(
                pygame.MOUSEBUTTONDOWN,
                button=1,
                pos=start
            )
        )
        app.handle_event(
            pygame.event.Event(pygame.MOUSEMOTION, pos=target)
        )
        app.handle_event(
            pygame.event.Event(
                pygame.MOUSEBUTTONUP,
                button=1,
                pos=target
            )
        )
    else:
        click(app, app.editor.palette[op].rect)

    assert app.program == []
    assert app.notification.is_open
    assert app.notification.panel.title == title


@pytest.mark.parametrize("action", ["Run", "Step"])
@pytest.mark.parametrize(
    "component,block,title",
    [
        ("wheels", DRIVE, "Wheels missing!"),
        ("battery", DRIVE, "Battery missing!"),
        ("gripper", {"op": "GRAB"}, "Gripper missing!"),
        ("battery", {"op": "GRAB"}, "Battery missing!")
    ]
)
def test_playback_rejects_missing_components(app, action, component, block, title):
    app.config.gripper = True
    setattr(app.config, component, False)
    app.program = [dict(block)]
    app.engine.reset(app.config)
    position = app.engine.get_snapshot()["robot"]["position"]

    app.playback(action)
    app.advance(FIXED_DT)

    assert app.runner.state == State.IDLE
    assert app.engine.get_snapshot()["robot"]["position"] == position
    assert app.notification.panel.title == title


@pytest.mark.parametrize(
    "button_name",
    ["open_button", "rename_button", "delete_button"]
)
def test_project_actions_warn_when_library_is_empty(app, button_name):
    app.page = "My Projects"

    click(app, getattr(app.projects_view, button_name).rect)

    assert app.projects == []
    assert app.notification.is_open
    assert app.notification.panel.title == "No saved projects!"


def test_clean_application_closes_without_confirmation(startup_app):
    startup_app.running = True

    startup_app.handle_event(pygame.event.Event(pygame.QUIT))

    assert startup_app.running is False
    assert startup_app.unsaved_popup.is_open is False


def test_cancel_exit_preserves_unsaved_program(startup_app):
    app = startup_app
    app.running = True
    app.program = [dict(DRIVE)]

    app.handle_event(pygame.event.Event(pygame.QUIT))

    assert app.running is True
    assert app.unsaved_popup.is_open
    click(app, app.unsaved_buttons["Cancel"].rect)

    assert app.running is True
    assert app.pending_project_action is None
    assert app.program == [DRIVE]


def test_discard_exit_does_not_save(startup_app):
    app = startup_app
    app.running = True
    app.program = [dict(DRIVE)]

    app.handle_event(pygame.event.Event(pygame.QUIT))
    click(app, app.unsaved_buttons["Discard"].rect)

    assert app.running is False
    assert not app.library.directory.exists()


def test_save_before_exit_preserves_program(startup_app):
    app = startup_app
    app.running = True
    app.program = [dict(DRIVE)]

    app.handle_event(pygame.event.Event(pygame.QUIT))
    click(app, app.unsaved_buttons["Save"].rect)

    assert app.running is True
    assert app.projects_view.popup.is_open

    app.projects_view.input_text = "Exit test"
    app.handle_event(
        pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)
    )

    assert app.running is False
    project_id = app.projects_view.active_id
    name, config, program, level = app.library.open(project_id)

    assert name == "Exit test"
    assert program == [DRIVE]
    assert level == "garden"
