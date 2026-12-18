---
title: "Input"
kind: context
generated: tools/gen_reference.py
header: "src/view/components/input.h:12"
registered_as: ""
---
# Input

The desktop window's keyboard, mouse and window state for the frame, written by the `Input` system from SDL events.

| | |
|---|---|
| Kind | context |
| Header | [`src/view/components/input.h:12`](../../../src/view/components/input.h#L12) |

## Description

Context variable of the host registry. `on` is a bitset indexed by `Input::Action` (`input.h:15`): FORWARD, BACKWARD, LEFT, RIGHT, PAUSE, RESIZE, MENU, DEBUG, EXIT, BACKSPACE, TAB, ROTATE_RIGHT, ROTATE_LEFT, ANGLE_UP, ANGLE_DOWN, UP, DOWN, SPRINT, VR_RIG, INTERACT, CURSOR. Key bits are levels (set on key down, cleared on key up, scancode table in `src/view/systems/input.cpp:14`); EXIT is set by Escape/window close; consumers that want an edge clear the bit (PAUSE: Time, VR_RIG: PlayerControl, CURSOR: MouseKeyboardInput, EXIT: Game). RESIZE, MENU, DEBUG and the arrow actions have no reader.

There are three layers of mouse buttons: `mouse*` are raw SDL state; `*Down` are the same filtered by the UI system (false while ImGui wants the mouse); `*Click` are one-frame presses, also cleared by UI over ImGui windows. Coordinates are window pixels.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `text` | `std::optional<std::array<char, SDL_TEXTINPUTEVENT_TEXT_SIZE>>` | nullopt | Pending UTF-8 text input; consumed and cleared by UI. |
| `on` | `std::bitset<Action::END_ENUM>` | all false | Action bits (see description). |
| `mousePos` | `glm::ivec2` | uninitialised | Cursor position in window pixels, updated only while focused. |
| `mouseWheel` | `glm::ivec2` | uninitialised (reset each frame) | Wheel of the last wheel event this frame (x, y), 0 otherwise. |
| `mouseDelta` | `glm::ivec2` | uninitialised (reset each frame) | Relative mouse motion summed over the frame (pixels). |
| `screenSize` | `glm::ivec2` | uninitialised | Window size in pixels. |
| `mouseLeft / mouseRight / mouseMiddle` | `bool` | false | Raw button state. |
| `leftDown / rightDown / middleDown` | `bool` | false | Button state, false while ImGui wants the mouse (set by UI). |
| `leftClick / rightClick / middleClick` | `bool` | false | Pressed this frame and not over ImGui. |
| `focused` | `bool` | false | The window has keyboard focus (SDL focus events). |
| `window_showing` | `bool` | true | False while minimised; the desktop renderer skips the frame. |

## Lifecycle

Emplaced by `InputSys`'s constructor; lives as long as the registry. `Game::start` requires it (gets it after init to watch EXIT), so every `dynamical` scene lists `Input`.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [BoxThrower](../systems/BoxThrower.md), [DesktopRoller](../systems/DesktopRoller.md), [renderer:ClassicRender](../systems/renderer_ClassicRender.md) |
| **W** write | [CameraWalk](../systems/CameraWalk.md), [DebugMenu](../systems/DebugMenu.md) |
| **RW** readwrite | [Input](../systems/Input.md), [MouseKeyboardInput](../systems/MouseKeyboardInput.md), [PlayerControl](../systems/PlayerControl.md), [Time](../systems/Time.md), [UI](../systems/UI.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [BoxThrower](../systems/BoxThrower.md) | system | Host | **R** | get | `leftClick`. |
| [CameraWalk](../systems/CameraWalk.md) | system | Host | **W** | find | Sets `EXIT` at the end when `exit` is true. |
| [DebugMenu](../systems/DebugMenu.md) | system | Host | **W** | get | Sets the `VR_RIG` bit from the button. |
| [DesktopRoller](../systems/DesktopRoller.md) | system | Host | **R** | find | FORWARD/BACKWARD/LEFT/RIGHT/SPRINT bits. |
| [Input](../systems/Input.md) | system | Host | **RW** | emplace, get | Emplaced in the constructor; per-frame fields reset, then written from SDL events (`on` bits, mouse, wheel, text, focus, window state, screen size). |
| [MouseKeyboardInput](../systems/MouseKeyboardInput.md) | system | Host | **RW** | get | Reads action bits, mouse delta, raw buttons, wheel; clears `CURSOR`. |
| [PlayerControl](../systems/PlayerControl.md) | system | Host | **RW** | get | Reads movement bits, `rightDown`, `mouseDelta`, `mouseWheel`; clears `VR_RIG`. |
| [Time](../systems/Time.md) | system | Host | **RW** | get | Reads and clears the `PAUSE` bit; reads `screenSize` to place its window. |
| [UI](../systems/UI.md) | system | Host | **RW** | get | Reads mouse, text, keys, focus, screen size; clears `text`; rewrites `leftDown/rightDown/middleDown` and the `*Click` flags. |
| [renderer:ClassicRender](../systems/renderer_ClassicRender.md) | renderer |  | **R** | find | window_showing |

## Side effects of those systems

### [BoxThrower](../systems/BoxThrower.md)

- Creates a dynamic box entity with a Jolt body per click.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

### [CameraWalk](../systems/CameraWalk.md)

- Reads vegetation species definitions and geometry from disk (once per species, on the main thread, during routing).
- Logs the chosen line, soil/herd scores and herds watched.
- Profiler: `profile::message` at start and end, `DY_FRAME_NAMED("Walk")` frames, a `Route the walk` zone.
- Ends the process (through `Input::EXIT`) with `exit`.

### [DebugMenu](../systems/DebugMenu.md)

- ImGui window `Dynamical`.
- Creates torch entities and dynamic boxes with Jolt bodies on demand; destroys torch entities on demand.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

### [DesktopRoller](../systems/DesktopRoller.md)

- Logs an error on invalid lean parameters.

### [Input](../systems/Input.md)

- Drains the process-wide SDL event queue (`SDL_PollEvent`); no other system sees SDL events afterwards.
- Reads the OS mouse state (`SDL_GetMouseState`).

### [MouseKeyboardInput](../systems/MouseKeyboardInput.md)

- Toggles SDL relative mouse mode and ImGui's `NoMouse` flag (global).

### [PlayerControl](../systems/PlayerControl.md)

- Toggles SDL relative mouse mode (global).

### [Time](../systems/Time.md)

- ImGui windows `Time` and `Frame time`.

### [UI](../systems/UI.md)

- Creates SDL system cursors and possibly the global ImGui context (constructor).
- Begins the global ImGui frame (`ImGui::NewFrame`).

### [renderer:ClassicRender](../systems/renderer_ClassicRender.md)

- Acquires and presents swapchain images
- GPU timestamp queries and logs of pass times (gpu_times)
- Host readback buffer for captures
- Records the desktop command buffer every frame (scene passes, sun rays and composite with ray tracing, overlays); GPU zone `Desktop`
- Logs a warning when gpu_times is asked and the graphics queue has no timestamps

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/view/game.cpp:215`](../../../src/view/game.cpp#L215) | **RW** | Game::start reads and clears the EXIT bit to end the main loop. |
| [`src/renderer/classic_render/classic_render.cpp:134`](../../../src/renderer/classic_render/classic_render.cpp#L134) | **R** | Skips acquiring the swapchain image while `window_showing` is false. |
| [`src/view/capture.cpp:137`](../../../src/view/capture.cpp#L137) | **W** | Capture pushes SDL events that InputSys turns into Input state (indirect). |

