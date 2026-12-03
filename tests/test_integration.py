import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import pytest

from roboforge.app import DEMO_PATH, FIXED_DT, RoboForgeApp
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
    position = tuple(app.engine.robot_body.position)
    assert position[0] > 140
    app.advance(1)
    assert tuple(app.engine.robot_body.position) == position
    app.playback("Run")
    app.advance(1)
    assert app.runner.state == State.COMPLETED
    app.playback("Reset")
    assert tuple(app.engine.robot_body.position) == (140, 260)
    assert app.runner.state == State.IDLE


def test_builder_configuration_reaches_physics(app):
    app.config.wheels = False
    app.program = [DRIVE]
    app.playback("Run")
    app.advance(1)
    assert tuple(app.engine.robot_body.position) == (140, 260)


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
