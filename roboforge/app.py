from pathlib import Path

import pygame

from roboforge.core.models import RobotConfig
from roboforge.core.physics_engine import PhysicsEngine
from roboforge.core.programming import ProgramRunner, State
from roboforge.core.storage import load_project, save_project
from roboforge.ui import theme
from roboforge.ui.builder_view import BuilderView
from roboforge.ui.home_view import HomeView
from roboforge.ui.navigation_bar import NavigationBar
from roboforge.ui.notification import NotificationPopup
from roboforge.ui.notification_manager import NotificationManager
from roboforge.ui.physics_view import PhysicsView
from roboforge.ui.program_view import ProgramView
from roboforge.ui.settings_popup import SettingsPopup
from roboforge.ui.widgets import Button

WINDOW_SIZE = (1280, 800)
FIXED_DT = 1 / 120
MAX_TICKS = 12
PROJECT_PATH = Path("robot_project.json")
DEMO_PATH = Path(__file__).resolve().parent.parent / "examples" / "demo_project.json"


class RoboForgeApp:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode(WINDOW_SIZE)
        pygame.display.set_caption("RoboForge")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(str(theme.FONT_BODY), 18)
        self.title_font = pygame.font.Font(str(theme.FONT_TITLE), 28)
        self.nav = NavigationBar(pygame.Rect(0, 0, WINDOW_SIZE[0], theme.NAV_HEIGHT))
        content = pygame.Rect(0, theme.NAV_HEIGHT, WINDOW_SIZE[0], WINDOW_SIZE[1] - theme.NAV_HEIGHT)
        self.settings_rect = pygame.Rect(WINDOW_SIZE[0] - 61, 13, 46, 46)
        self.home = HomeView(content)
        self.settings = SettingsPopup(self.screen.get_rect())
        self.notification = NotificationPopup(self.screen.get_rect())
        self.notices = NotificationManager(self.notification)
        self.builder = BuilderView(content)
        self.editor = ProgramView(content)
        self.simulation = PhysicsView(pygame.Rect(30, 151, 1220, 566))
        self.sim_buttons = {
            label: Button(pygame.Rect(30 + i * 120, 94, 105, 37), label)
            for i, label in enumerate(("Run", "Pause", "Reset", "Step"))
        }
        self.project_buttons = {
            label: Button(pygame.Rect(30 + i * 180, 193, 160, 38), label)
            for i, label in enumerate(("Save project", "Load project", "Load demo"))
        }
        self.page = "Home"
        self.running = False
        self.config = RobotConfig()
        self.program = []
        self.engine = PhysicsEngine(self.config)
        self.runner = ProgramRunner(self.program)
        self.accumulator = 0.0
        self.step_target = None
        self.goal = False
        self.message = ""

    def reset_simulation(self):
        self.runner = ProgramRunner(self.program)
        self.engine.reset(self.config)
        self.accumulator = 0.0
        self.step_target = None
        self.goal = False
        self.message = ""

    def _pause(self):
        self.runner.pause()
        self.engine.set_controls(0, 0)
        self.accumulator = 0.0
        self.step_target = None

    def playback(self, action):
        if action == "Reset":
            self.reset_simulation()
            return
        if action == "Pause":
            self._pause()
            return
        if self.runner.state == State.RUNNING:
            return

        try:
            if self.goal or self.runner.state in (State.IDLE, State.COMPLETED, State.ERROR):
                self.reset_simulation()
            self.runner.start()
        except ValueError as error:
            self.message = str(error)
            return
        self.step_target = self.runner.index + 1 if action == "Step" else None
        if not self.program:
            self.message = "Add blocks in Programming to start."

    def advance(self, frame_dt):
        if self.runner.state != State.RUNNING:
            return
        self.accumulator += min(frame_dt, FIXED_DT * MAX_TICKS)
        for _ in range(MAX_TICKS):
            if self.accumulator + 1e-12 < FIXED_DT:
                break
            if not self.runner.update(FIXED_DT, self.engine):
                self.message = self.runner.error
                self.accumulator = 0.0
                self.step_target = None
                break
            self.engine.step(FIXED_DT)
            self.runner.finish_tick(FIXED_DT, self.engine)
            self.accumulator = max(0.0, self.accumulator - FIXED_DT)

            if self.engine.goal_reached():
                self.goal = True
                self.message = "Goal reached!"
                self._pause()
                break
            if self.runner.state == State.COMPLETED:
                self.accumulator = 0.0
                self.step_target = None
                break
            if self.runner.index == self.step_target:
                self._pause()
                break

    def _project_action(self, action):
        try:
            if action == "Save project":
                save_project(PROJECT_PATH, self.config, self.program)
                self.message = f"Saved {PROJECT_PATH}"
            elif self.runner.state != State.RUNNING:
                path = DEMO_PATH if action == "Load demo" else PROJECT_PATH
                self.config, self.program = load_project(path)
                self.editor.reset_selection()
                self.reset_simulation()
                self.message = f"Loaded {path.name}"
        except ValueError as error:
            self.message = str(error)

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
            return
        if self.settings.popup.is_open:
            self.settings.handle_event(event)
            return
        if self.notification.handle_event(event):
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.settings_rect.collidepoint(event.pos):
            self.settings.show()
            return
        page = self.nav.handle_event(event)
        if page is not None:
            self.page = page
            self.message = ""
            return

        playing = self.runner.state == State.RUNNING
        self.editor.locked = playing
        if self.page == "Home":
            target = self.home.handle_event(event)
            if target == "Settings":
                self.settings.show()
            elif target:
                self.page = target
        elif self.page == "Builder" and not playing:
            if self.notices.builder_event(event, self.builder, self.config) and self.engine.config != self.config:
                self.reset_simulation()
        elif self.page == "Programming":
            if self.notices.programming_event(event, self.editor, self.program):
                self.reset_simulation()
            if self.editor.page_request is not None:
                self.page = self.editor.page_request
                self.editor.page_request = None
        elif self.page == "Simulation":
            self.sim_buttons["Run"].enabled = not playing
            self.sim_buttons["Step"].enabled = not playing
            self.sim_buttons["Pause"].enabled = playing
            for action, button in self.sim_buttons.items():
                if button.handle_event(event):
                    self.playback(action)
                    break
        elif self.page == "My Projects":
            for action, button in self.project_buttons.items():
                button.enabled = not playing or action == "Save project"
                if button.handle_event(event):
                    self._project_action(action)
                    break

    def _label(self, text, position, *, title=False):
        font = self.title_font if title else self.font
        self.screen.blit(font.render(text, True, theme.TEXT_ON_BEIGE), position)

    def draw(self):
        self.screen.fill(theme.BACKGROUND)
        self.nav.draw(self.screen, self.page)
        state = self.runner.state
        playing = state == State.RUNNING
        if self.page == "Builder":
            self.builder.draw(self.screen, self.config)
            if playing:
                self._label("Pause the simulation to edit the robot.", (30, 771))
        elif self.page == "Programming":
            self.editor.locked = playing
            self.editor.active_index = self.runner.index if state in (State.RUNNING, State.PAUSED) else None
            self.editor.draw(self.screen, self.program, self.config)
            if playing:
                self._label("Pause the simulation to edit blocks.", (30, 771))
        elif self.page == "Simulation":
            self.sim_buttons["Run"].enabled = not playing
            self.sim_buttons["Step"].enabled = not playing
            self.sim_buttons["Pause"].enabled = playing
            for button in self.sim_buttons.values():
                button.draw(self.screen)
            label = "GOAL REACHED" if self.goal else state.value
            if state in (State.RUNNING, State.PAUSED) and not self.goal:
                label += f"  |  Block {self.runner.index + 1}/{len(self.program)}"
            self._label(label, (536, 103))
            self.simulation.draw(self.screen, self.engine)
            self._label(self.message or self.runner.error, (30, 746))
        elif self.page == "My Projects":
            self._label("My Projects", (30, 105), title=True)
            self._label(f"Project file  {PROJECT_PATH}", (30, 153))
            for action, button in self.project_buttons.items():
                button.enabled = not playing or action == "Save project"
                button.draw(self.screen)
            self._label(self.message, (30, 260))
        else:
            self.home.draw(self.screen)
        self.notification.draw(self.screen)
        self.settings.draw(self.screen)

    def run(self):
        self.running = True
        try:
            while self.running:
                frame_dt = self.clock.tick(60) / 1000
                for event in pygame.event.get():
                    self.handle_event(event)
                    if not self.running:
                        break
                if self.running:
                    self.advance(frame_dt)
                    self.draw()
                    pygame.display.flip()
        finally:
            pygame.quit()
