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
