# RoboForge

**GitHub repository:** https://github.com/Mihnea44556/RoboForge

## About the project

RoboForge is a desktop application where users can build a robot from predefined components, create programs using visual blocks, and test the robot in a 2D physics simulation. The goal is to make it possible to experiment with robot movement, sensors, obstacles, and interactions without writing code for each robot.

The application includes a Robot Builder, a visual programming editor, and a simulation with three maps: **Garden**, **City**, and **Tech Lab**. Users can run a program or control their robot manually using the keyboard. Robots can also interact with movable crates when a gripper is installed.

## Technologies used

- **Python** – application logic and object-oriented structure.
- **pygame-ce** – window, user interface, input handling, and rendering.
- **Pymunk** – 2D physics, movement, collisions, raycasting, and object constraints.
- **JSON** – project data, saved configurations, and settings.
- **pytest** – automated tests.
- **Git and GitHub** – version control and team collaboration.

## Installation and running

**Requirements:** Python 3.11 or newer and `pip`.

1. Download or extract the project and open a terminal in the folder containing `main.py` and `requirements.txt`.
2. Optionally create and activate a virtual environment:

   **Linux/macOS:**
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

   **Windows:**
   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   ```

3. Install the dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Start RoboForge:

   ```bash
   python main.py
   ```

On Windows, `py` can be used instead of `python` if necessary. Run these commands from the **project root**, because some saved files are stored relative to that folder.

### Running the tests

From the same folder, run:

```bash
python -m pytest -q
```

The test suite includes physics, Builder, UI, programming, storage, and integration tests.

## How to use RoboForge

1. **Builder:** Start with a chassis and install the parts you want: wheels, battery, front sensor, and gripper. Adjust the motor power using the slider. Components affect what the robot can do; for example, it cannot drive without the required movement components.
2. **Programming:** Add and arrange blocks such as `DRIVE`, `TURN_LEFT`, `TURN_RIGHT`, `IF_OBSTACLE`, `GRAB`, and `RELEASE`. Change instruction parameters in the editor. Sensor and gripper operations require the corresponding installed components.
3. **Simulation:** Choose the **Garden**, **City**, or **Tech Lab** map. In **Programming** control mode, use **Run**, **Pause**, **Reset**, and **Step** to execute the instructions and observe the robot.
4. **Manual control:** In Simulation, select **Keyboard** mode. Use **W/S** (or **Up/Down**) to move forward/backward, **A/D** (or **Left/Right**) to turn, and **E** to grab or release a nearby crate when the robot has a gripper.
5. **Projects:** Use **My Projects** to create, open, save, rename, and delete projects. A saved project includes the robot configuration, programming blocks, and selected map. The application also warns about unsaved changes when switching projects or exiting.
6. **Settings:** Adjust available options such as FPS display, informational notifications, and project sorting.

A sample JSON project is available in `examples/demo_project.json`.

## How the application is organized

The project uses a modular, object-oriented structure that keeps the interface, programming logic, and physics separate.

- `roboforge/core/models.py` – robot configuration and validation.
- `roboforge/core/physics_engine.py` – movement, collisions, sensors, crates, gripper, and simulation state.
- `roboforge/core/levels.py` – level definitions and collision layouts.
- `roboforge/core/programming.py` – programming blocks, validation, and execution.
- `roboforge/core/storage.py` – JSON project storage and the project library.
- `roboforge/ui/` – Builder, programming editor, simulation rendering, navigation, and other UI components.
- `roboforge/assets/` – images, map artwork, and fonts.
- `roboforge/app.py` – main application loop and integration between modules.
- `tests/` – automated tests for the different modules.

The Builder changes the robot configuration. The programming interpreter or keyboard produces control commands, which are passed to the same physics engine. The physics engine updates the simulation, and the UI displays the result.

## Team contributions

### Busuioc Mihnea-Damian – Physics & Robot Systems

**Development branch:** `physics-engine`

**Main files:** `experiments/physics_prototype.py`, `roboforge/core/models.py`, `roboforge/core/levels.py`, `roboforge/core/physics_engine.py`, `roboforge/ui/physics_view.py`, and `tests/test_physics.py`.

The physics work focused on the robot's physical behavior and the simulation engine. This started with a standalone Pymunk prototype and continued with the main `RobotConfig` model, its validation rules, and the top-down physics system. Movement uses forces and torque rather than directly changing the robot's position. The engine includes fixed-step updates, damping, speed limits, walls, obstacles, component restrictions, a front-facing raycast sensor, and goal detection.

Dynamic crates and the gripper's range checks, attachment, carrying, and release behavior were also implemented. Resetting the simulation restores the robot, crates, controls, and gripper state. Simulation snapshots keep rendering separate from physics. In `PhysicsView`, the supplied robot/component artwork was connected to the physics state, with viewport scaling and coordinate conversion. Collision layouts matching the Tech Lab, City, and Garden maps were created, along with physics regression tests.

### Barbu Ioana-Steliana – Visual Builder, UI & Artwork

**Development branch:** `feat/visual-builder`

**Main modules and resources:** `roboforge/ui/builder_view.py`, `widgets.py`, `theme.py`, `component_info.py`, `navigation_bar.py`, `home_view.py`, `settings_popup.py`, `my_projects_view.py`, shared visual layouts in `program_view.py` and `simulation_view.py`, `roboforge/assets/`, and Builder/UI tests.

The UI work covered the visual side of RoboForge. This includes the Robot Builder, component installation and removal, drag-to-install interactions, the motor-power slider, and information panels for the chassis, wheels, battery, sensor, and gripper. It also included reusable UI elements, the shared theme and typography, navigation, Home, Settings, My Projects, the Simulation layout, and visual styling for the programming editor.

The supplied artwork includes robot and component drawings, gripper graphics, map backgrounds, obstacle graphics, and map-position metadata. Other work included project dialogs, notifications, settings controls and settings-file persistence, and UI tests.

### Peptea Miruna Andreea – Visual Programming & Application Integration

**Development branch:** `feat/programming`

**Main files:** `main.py`, `roboforge/app.py`, `roboforge/core/programming.py`, `roboforge/core/storage.py`, functional programming-editor work in `roboforge/ui/program_view.py`, and `tests/test_programming.py`, `tests/test_storage.py`, and `tests/test_integration.py`.

The programming and integration work focused on the programming logic and connecting the different modules into the finished application. This includes the main event loop, fixed-timestep accumulator, page navigation, and `ProgramRunner`. The runner handles execution states and the `DRIVE`, `TURN_LEFT`, `TURN_RIGHT`, `IF_OBSTACLE`, `GRAB`, and `RELEASE` instructions. Other work included program validation, block limits, editing, reordering, drag-and-drop, execution highlighting, and Run/Pause/Resume/Reset/Step behavior.

The application integrates the final physics engine, `PhysicsView`, Builder, shared UI components, and artwork. It also supports the choice between Programming and Keyboard modes, WASD movement, E-key interaction, and separation of the two control sources. The storage system supports JSON validation, saving/loading projects, and compatibility with older project data. The project library includes stable IDs and new/open/save/rename/delete actions, unsaved-change handling, map selection, and application settings. Programming, storage, and integration tests were also written.

### Collaboration and final adjustments

The three parts were developed separately and then brought together. The UI and artwork work supplied the visual designs and assets. The physics work connected the simulation graphics to physical objects and created collision layouts matching the map artwork. The programming and integration work connected the modules, user actions, and application flow.

Some final refinements were shared between the team members: updating the default robot to start with only the chassis, making tests install required parts explicitly, showing gripper status in the programming interface, improving GRAB/RELEASE labels and colors, fixing palette and sidebar layouts, refining notifications, validating component requirements, selecting Garden as the initial map, and handling project actions and unsaved changes. Each member focused mainly on their assigned modules while coordinating changes that affected the others.

## Difficulties encountered and solutions

- **Integrating separately developed modules:** Some modules were initially developed independently, so their expected interfaces and data structures needed to be aligned. We agreed on the main physics and configuration interfaces and adapted the application to use the same implementations.
- **Matching the maps to the physics world:** The illustrated maps and Pymunk use different coordinate sizes. We used scaling and coordinate conversion, plus level-specific obstacle definitions, so the robot and collisions match the artwork.
- **Keeping simulation and controls synchronized:** Visual programming, manual keyboard input, and physics all need to work together without interfering with one another. We kept both control modes connected to one physics engine and used fixed-timestep simulation updates.
- **Connecting robot components to behavior:** Movement, sensor instructions, and grabbing should only work when the required parts are installed. We added configuration checks and user-facing warnings or errors for missing components.
- **Managing projects and UI state:** Opening a different project or closing the application could lose unsaved changes. We added save/load validation, project management actions, and confirmation when there are unsaved changes.
