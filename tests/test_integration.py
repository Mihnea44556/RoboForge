import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest

from roboforge.app import DEMO_PATH, FIXED_DT, RoboForgeApp
from roboforge.core.physics_engine import PhysicsEngine
from roboforge.core.programming import State
from roboforge.core.storage import load_project


DRIVE = {"op": "DRIVE", "power": 1, "duration": 0.1}


@pytest.fixture
def app():
    instance = RoboForgeApp()
    yield instance
    pygame.quit()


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
    app.config.wheels = False
    app.program = [DRIVE]
    app.playback("Run")
    app.advance(1)
    assert app.engine.get_snapshot()["robot"]["position"] == (140, 270)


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
def test_select_render_and_restore_map(app, level_id, tmp_path, monkeypatch):
    from roboforge.core.levels import LEVELS

    path = tmp_path / "project.json"
    monkeypatch.setattr("roboforge.app.PROJECT_PATH", path)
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
    app.select_map("default")
    app._project_action("Load project")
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


def test_simulation_reports_missing_sensor_at_block_entry(app):
    app.page = "Simulation"
    app.config.front_sensor = False
    app.program = [
        DRIVE,
        {"op": "IF_OBSTACLE", "distance": 90, "then": DRIVE, "else": DRIVE},
    ]
    click(app, app.simulation.buttons["Run"].rect)
    app.advance(12 * FIXED_DT)
    assert app.runner.index == 1
    assert app.runner.state == State.RUNNING
    app.advance(FIXED_DT)
    assert app.runner.state == State.ERROR
    assert "front sensor" in app.runner.error
