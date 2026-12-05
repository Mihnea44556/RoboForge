from copy import deepcopy
from pathlib import Path

import pygame

from roboforge.core.levels import LEVELS
from roboforge.core.models import RobotConfig
from roboforge.core.physics_engine import PhysicsEngine
from roboforge.core.programming import ProgramRunner, State
from roboforge.core.storage import ProjectLibrary, load_project
from roboforge.ui import theme
from roboforge.ui.builder_view import BuilderView
from roboforge.ui.home_view import HomeView
from roboforge.ui.my_projects_view import MyProjectsView
from roboforge.ui.navigation_bar import NavigationBar
from roboforge.ui.notification import NotificationPopup
from roboforge.ui.notification_manager import NotificationManager
from roboforge.ui.physics_view import PhysicsView
from roboforge.ui.program_view import ProgramView
from roboforge.ui.settings_popup import SettingsPopup
from roboforge.ui.simulation_view import SimulationView
from roboforge.ui.widgets import Button, Popup

WINDOW_SIZE = (1280, 800)
FIXED_DT = 1 / 120
MAX_TICKS = 12
PROJECT_PATH = Path("robot_project.json")
PROJECT_DIRECTORY = Path("projects")
DEMO_PATH = Path(__file__).resolve().parent.parent / "examples" / "demo_project.json"


class RoboForgeApp:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode(WINDOW_SIZE)
        pygame.display.set_caption("RoboForge")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(str(theme.FONT_BODY), 18)
        self.nav = NavigationBar(pygame.Rect(0, 0, WINDOW_SIZE[0], theme.NAV_HEIGHT))
        content = pygame.Rect(0, theme.NAV_HEIGHT, WINDOW_SIZE[0], WINDOW_SIZE[1] - theme.NAV_HEIGHT)
        self.home = HomeView(content)
        self.settings = SettingsPopup(self.screen.get_rect())
        self.notification = NotificationPopup(self.screen.get_rect())
        self.notices = NotificationManager(self.notification, self.settings.values)
        self.builder = BuilderView(content)
        self.editor = ProgramView(content)
        self.simulation = SimulationView(content)
        self.physics_view = PhysicsView(self.simulation.world_rect)
        self.projects_view = MyProjectsView(content)
        self.library = ProjectLibrary(PROJECT_DIRECTORY)
        self.projects = []
        self.pending_project_action = None
        self.unsaved_popup = Popup(pygame.Rect(380, 285, 520, 200), "Unsaved Changes")
        self.unsaved_buttons = {
            label: Button(pygame.Rect(410 + index * 155, 415, 140, 38), label)
            for index, label in enumerate(("Save", "Discard", "Cancel"))
        }
        self.project_status = ""
        self.page = "Home"
        self.running = False
        self.config = RobotConfig()
        self.program = []
        self.level_id = "garden"
        self.saved_project = self._project_content()
        self.refresh_projects()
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
            and not self.projects_view.popup.is_open
        )

    def _change_page(self, page):
        if self.page == "Simulation" and self.simulation.control_mode == "Keyboard":
            self._pause()
        self.page = page
        self.message = ""
        if page == "My Projects":
            self.refresh_projects()

    def playback(self, action):
        if action == "Reset":
            self.reset_simulation()
            return
        if action == "Pause":
            self._pause()
            return
        if self.runner.state == State.RUNNING or self.simulation.control_mode == "Keyboard":
            return
        if not self.notices.check_gripper_program(self.program, self.config):
            return
        if not self.notices.check_sensor_program(self.program, self.config):
            return
        if not self.notices.check_motor_components(self.program, self.config):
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
                self.engine.set_controls(0, 0)

                if self.runner.state == State.ERROR:
                    self.notices.show(
                        "simulation_error",
                        reason=self.runner.error
                    )

                break
            self.engine.step(FIXED_DT)
            if programmed:
                self.runner.finish_tick(FIXED_DT, self.engine)
            self.accumulator = max(0.0, self.accumulator - FIXED_DT)

            if self.engine.goal_reached():
                self.goal = True
                self.message = "Goal reached!"
                self._pause()
                self.notices.show("goal_reached")
                break
            if programmed and self.runner.state == State.COMPLETED:
                self.accumulator = 0.0
                self.step_target = None
                break
            if programmed and self.runner.index == self.step_target:
                self._pause()
                break

    def _project_content(self):
        return deepcopy((self.config, self.program, self.level_id))

    def refresh_projects(self):
        try:
            self.projects, invalid = self.library.list(self.settings.values["project_sort"])
        except OSError as error:
            self.project_status = f"Could not list projects: {error.strerror}"
            return
        view = self.projects_view
        view.page = min(view.page, max(0, (len(self.projects) - 1) // len(view.cards)))
        if not any(record["id"] == view.selected_id for record in self.projects):
            view.selected_id = None
        self.project_status = f"Skipped {invalid} invalid project file(s)." if invalid else ""

    def _activate_project(self, project_id, name, config, program, level):
        self.projects_view.active_id = project_id
        self.projects_view.selected_id = project_id
        self.projects_view.current_name = name
        self.config, self.program = config, program
        self.editor.reset_selection()
        self.select_map(level)
        self.saved_project = self._project_content()

    def _save_current(self, project_id=None, name=None):
        view = self.projects_view
        name = view.current_name if name is None else name
        project_id = self.library.save(name, self.config, self.program, self.level_id, project_id)
        view.active_id = view.selected_id = project_id
        view.current_name = name
        self.saved_project = self._project_content()
        self.refresh_projects()
        self.notices.show("project_saved", filename=name)

    def _project_action(self, action, *, discard=False):
        if isinstance(action, str):
            action = {"Load demo": ("demo",), "Load project": ("legacy",),
                      "Save project": ("save", self.projects_view.active_id)}[action]
        command, *args = action
        if command in ("no_saved_projects", "project_not_selected"):
            self.notices.show(command)
            return
        view = self.projects_view
        if command in ("new", "open", "demo", "legacy"):
            if self.runner.state == State.RUNNING:
                self.notification.show("Simulation running", "Pause the program before opening a project.", "warning")
                return
            if not discard and self.saved_project != self._project_content():
                self.pending_project_action = action
                self.unsaved_popup.show()
                return
        try:
            if command == "save":
                if args[0] is None:
                    view.show_save_dialog(view.current_name)
                    return
                self._save_current(args[0])
            elif command == "save_as":
                self._save_current(name=args[0])
                if self.pending_project_action is not None:
                    self._continue_project_action()
            elif command == "new":
                config = RobotConfig()
                project_id = self.library.save(args[0], config, [], "garden")
                self._activate_project(project_id, args[0], config, [], "garden")
            elif command == "open":
                name, config, program, level = self.library.open(args[0])
                self._activate_project(args[0], name, config, program, level)
                self.notices.show("project_loaded", filename=name)
            elif command in ("demo", "legacy"):
                path = DEMO_PATH if command == "demo" else PROJECT_PATH
                config, program, level = load_project(path, include_level=True)
                self._activate_project(None, "Demo" if command == "demo" else config.name, config, program, level)
            elif command == "rename":
                project_id, name = args
                self.library.rename(project_id, name)
                if view.active_id == project_id:
                    view.current_name = name
            elif command == "delete":
                project_id = args[0]
                self.library.delete(project_id)
                if view.active_id == project_id:
                    view.active_id = None
                    self.saved_project = None
            self.refresh_projects()
        except (OSError, ValueError) as error:
            self.pending_project_action = None
            self.notification.show("Project error", str(error), "error")

    def _continue_project_action(self):
        action = self.pending_project_action
        self.pending_project_action = None

        if action == ("quit",):
            self.running = False
        elif action is not None:
            self._project_action(action, discard=True)

    def _handle_unsaved(self, event):
        for label, button in self.unsaved_buttons.items():
            if not button.handle_event(event):
                continue
            self.unsaved_popup.is_open = False
            if label == "Discard":
                self._continue_project_action()
            elif label == "Cancel":
                self.pending_project_action = None
            elif self.projects_view.active_id is None:
                self.projects_view.show_save_dialog(self.projects_view.current_name)
            else:
                try:
                    self._save_current(self.projects_view.active_id)
                except (OSError, ValueError) as error:
                    self.pending_project_action = None
                    self.notification.show("Project error", str(error), "error")
                    return
                self._continue_project_action()
            return
        self.unsaved_popup.handle_event(event)
        if not self.unsaved_popup.is_open:
            self.pending_project_action = None

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            # Preserve an existing exit confirmation or save dialog
            if self.pending_project_action == ("quit",):
                return

            self._pause()

            if self.saved_project != self._project_content():
                self.settings.popup.is_open = False
                self.projects_view.popup.is_open = False
                self.projects_view.dialog_mode = None
                self.notification.is_open = False
                self.pending_project_action = ("quit",)
                self.unsaved_popup.show()
            else:
                self.running = False

            return
        if self.unsaved_popup.is_open:
            self._handle_unsaved(event)
            return
        if self.projects_view.popup.is_open:
            action = self.projects_view.handle_event(event, self.projects)
            if action is not None:
                self._project_action(action)
            elif not self.projects_view.popup.is_open:
                self.pending_project_action = None
            return
        if self.settings.popup.is_open:
            if self.settings.handle_event(event):
                self.refresh_projects()
            return
        if self.notification.handle_event(event):
            return
        page = self.nav.handle_event(event)
        if page == "Settings":
            if self._manual_active():
                self._pause()
            self.settings.show()
            return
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
            if self.notices.programming_event(
                    event, self.editor, self.program, self.config
            ):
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
            elif action is not None:
                self.playback(action)
        elif self.page == "My Projects":
            action = self.projects_view.handle_event(event, self.projects)
            if action is not None:
                self._project_action(action)

    def _label(self, text, position):
        self.screen.blit(self.font.render(text, True, theme.TEXT_ON_BEIGE), position)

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
            self.projects_view.draw(self.screen, self.projects)
            if self.project_status:
                self._label(self.project_status, (20, 780))
        else:
            self.home.draw(self.screen)
        if self.settings.values["show_fps"]:
            self._label(f"{self.clock.get_fps():.0f} FPS", (20, 780))
        self.notification.draw(self.screen)
        self.projects_view.draw_popup(self.screen)
        if self.unsaved_popup.is_open:
            self.unsaved_popup.draw(self.screen)
            self._label("Save changes before continuing?", (410, 355))
            for button in self.unsaved_buttons.values():
                button.draw(self.screen)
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
