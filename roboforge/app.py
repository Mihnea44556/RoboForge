from pathlib import Path

import pygame

from roboforge.core.levels import LEVELS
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
from roboforge.ui.simulation_view import SimulationView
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
        self.simulation = SimulationView(content)
        self.physics_view = PhysicsView(self.simulation.world_rect)
        self.project_buttons = {
            label: Button(pygame.Rect(30 + i * 180, 193, 160, 38), label)
            for i, label in enumerate(("Save project", "Load project", "Load demo"))
        }
        self.page = "Home"
        self.running = False
        self.config = RobotConfig()
        self.program = []
        self.level_id = "default"
        self.engine = PhysicsEngine(self.config, LEVELS[self.level_id])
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

    def select_map(self, level_id):
        self.level_id = level_id
        self.simulation.selected_map = level_id
        self.engine = PhysicsEngine(self.config, LEVELS[level_id])
        self.reset_simulation()

    def _pause(self):
        self.runner.pause()
        self.engine.set_controls(0, 0)
        self.accumulator = 0.0
        self.step_target = None

    def _manual_active(self):
        return (
            self.page == "Simulation"
            and self.simulation.control_mode == "Keyboard"
            and not self.goal
            and not self.settings.popup.is_open
            and not self.notification.is_open
        )

    def _change_page(self, page):
        if self.page == "Simulation" and self.simulation.control_mode == "Keyboard":
            self._pause()
        self.page = page
        self.message = ""

    def playback(self, action):
        if action == "Reset":
            self.reset_simulation()
            return
        if action == "Pause":
            self._pause()
            return
        if self.runner.state == State.RUNNING or self.simulation.control_mode == "Keyboard":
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
        manual = self._manual_active()
        programmed = self.simulation.control_mode == "Programming" and self.runner.state == State.RUNNING
        if not (manual or programmed):
            return
        if manual:
            keys = pygame.key.get_pressed()
            focused = pygame.key.get_focused()
            drive = int(keys[pygame.K_w] or keys[pygame.K_UP]) - int(keys[pygame.K_s] or keys[pygame.K_DOWN])
            turn = int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - int(keys[pygame.K_a] or keys[pygame.K_LEFT])
            self.engine.set_controls(drive if focused else 0, turn if focused else 0)
        self.accumulator += min(frame_dt, FIXED_DT * MAX_TICKS)
        for _ in range(MAX_TICKS):
            if self.accumulator + 1e-12 < FIXED_DT:
                break
            if programmed and not self.runner.update(FIXED_DT, self.engine):
                self.message = self.runner.error
                self.accumulator = 0.0
                self.step_target = None
                break
            self.engine.step(FIXED_DT)
            if programmed:
                self.runner.finish_tick(FIXED_DT, self.engine)
            self.accumulator = max(0.0, self.accumulator - FIXED_DT)

            if self.engine.goal_reached():
                self.goal = True
                self.message = "Goal reached!"
                self._pause()
                break
            if programmed and self.runner.state == State.COMPLETED:
                self.accumulator = 0.0
                self.step_target = None
                break
            if programmed and self.runner.index == self.step_target:
                self._pause()
                break

    def _project_action(self, action):
        try:
            if action == "Save project":
                save_project(PROJECT_PATH, self.config, self.program, level_id=self.level_id)
                self.message = f"Saved {PROJECT_PATH}"
            elif self.runner.state != State.RUNNING:
                path = DEMO_PATH if action == "Load demo" else PROJECT_PATH
                self.config, self.program, level_id = load_project(path, include_level=True)
                self.editor.reset_selection()
                self.select_map(level_id)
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
            if self._manual_active():
                self._pause()
            self.settings.show()
            return
        page = self.nav.handle_event(event)
        if page is not None:
            self._change_page(page)
            return

        playing = self.runner.state == State.RUNNING
        self.editor.locked = playing
        if self.page == "Home":
            target = self.home.handle_event(event)
            if target == "Settings":
                self.settings.show()
            elif target:
                self._change_page(target)
        elif self.page == "Builder" and not playing:
            if self.notices.builder_event(event, self.builder, self.config) and self.engine.config != self.config:
                self.reset_simulation()
        elif self.page == "Programming":
            if self.notices.programming_event(event, self.editor, self.program):
                self.reset_simulation()
            if self.editor.page_request is not None:
                self._change_page(self.editor.page_request)
                self.editor.page_request = None
        elif self.page == "Simulation":
            if event.type == pygame.WINDOWFOCUSLOST and self.simulation.control_mode == "Keyboard":
                self._pause()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_e and self._manual_active():
                if self.engine.is_carrying():
                    self.engine.release()
                else:
                    self.engine.try_grab()
                return
            action = self.simulation.handle_event(event, engine_ready=True, playing=playing)
            if action == "Map changed":
                self.select_map(self.simulation.selected_map)
            elif action == "Mode changed":
                self._pause()
                self.runner.reset()
                self.message = ""
            elif action == "Save project":
                if self._manual_active():
                    self._pause()
                self._project_action(action)
                self.notification.show("Project", self.message, "info")
            elif action is not None:
                self.playback(action)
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
            self.simulation.draw(self.screen, self.engine, self.runner, self.goal)
            self.physics_view.draw(self.screen, self.engine, show_telemetry=False)
            self._label(self.message or self.runner.error, (340, 781))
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
