---
title: "Input"
kind: system
generated: tools/gen_reference.py
class: "InputSys"
scope: "Host"
---
# Input
Pumps the SDL event queue once a frame into the `Input` context variable (keys as action bits, mouse buttons, motion, wheel, text, window state).
| | |
|---|---|
| Kind | system |
| Class | `InputSys` |
| Scope | Host |
| Needs renderer | yes |
| Sources | [`src/view/systems/input.h:9`](../../../src/view/systems/input.h#L9), [`src/view/systems/input.cpp:36`](../../../src/view/systems/input.cpp#L36), [`src/view/systems/input.cpp:44`](../../../src/view/systems/input.cpp#L44) |

## Functionality

`InputSys` is the only reader of the SDL event queue in `dynamical`. Its constructor emplaces the `Input` context variable (`input.cpp:36`), so every later system can `reg.ctx().get<Input>()`.

Every `tick` (`input.cpp:44`) first clears the one-frame fields: `leftClick`, `rightClick`, `middleClick`, `mouseWheel` and `mouseDelta`. It then drains `SDL_PollEvent` (`input.cpp:55`):

- window events: `RESIZED` sets the `Input::RESIZE` bit (never cleared nor read anywhere in the engine today), `FOCUS_GAINED`/`FOCUS_LOST` set `focused`, `RESTORED`/`MINIMIZED` set `window_showing` (the desktop renderer skips acquiring a swapchain image while it is false, `classic_render.cpp:134`);
- `SDL_QUIT` or Escape sets the `Input::EXIT` bit, which `Game::start` turns into the end of the main loop;
- key down/up of a scancode in the static `actionMap` (`input.cpp:14`) sets/clears the matching bit of `Input::on`: W/S/A/D = FORWARD/BACKWARD/LEFT/RIGHT, P = PAUSE, Space = UP, left Ctrl = DOWN, left Shift = SPRINT, R = VR_RIG, E = INTERACT, left Alt = CURSOR, M = MENU, K = DEBUG, Backspace, Tab, arrow keys = ROTATE_LEFT/ROTATE_RIGHT/ANGLE_UP/ANGLE_DOWN. Bits are levels (down while held); systems that want an edge clear the bit themselves (Time clears PAUSE, PlayerControl clears VR_RIG, MouseKeyboardInput clears CURSOR, Game clears EXIT). MENU, DEBUG, the arrows and RESIZE have no reader;
- mouse buttons set both the raw state (`mouseLeft`/`mouseRight`/`mouseMiddle`) and the UI-filtered state (`leftDown`...), and a press sets the one-frame `*Click`;
- mouse motion accumulates `mouseDelta` (relative motion, used by mouse look), the wheel overwrites `mouseWheel` with the last event's x/y, text input stores the UTF-8 chunk in `input.text` (UI forwards it to ImGui and clears it).

After the queue, `screenSize` is read from `SDL_GetWindowSize` on the window of the `Context*` context variable, and `mousePos` from `SDL_GetMouseState` only while the window is focused.

Capture scripts push synthetic SDL events (`Capture::sendInput`, `capture.cpp:137`) before the systems tick, so scripted input arrives through this system like real input.

## Lifecycle

### `tick`

Clears the per-frame fields, drains SDL events into `Input`, reads the window size and, when focused, the mouse position.

## Expected behaviour

- `Input` exists in the context as soon as the system is constructed (before any preinit).
- `leftClick`/`rightClick`/`middleClick`, `mouseWheel` and `mouseDelta` only hold this frame's events.
- Escape or closing the window sets `Input::EXIT`; Game ends the loop on the next frame.
- Action bits stay set while the key is held.

## Ordering

First of `host.pre` in every desktop scene (`Input`, `UI`, ...): every system that reads `Input` must come after it. UI must follow it directly to filter mouse state for ImGui.

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Input`](../components/Input.md) | **RW** (readwrite) | emplace, get | Emplaced in the constructor; per-frame fields reset, then written from SDL events (`on` bits, mouse, wheel, text, focus, window state, screen size). |
| [`Context`](../components/Context.md) | **R** (read) | get | `Context*` context variable: `ctx.win` for `SDL_GetWindowSize`. |

## Side effects

- Drains the process-wide SDL event queue (`SDL_PollEvent`); no other system sees SDL events afterwards.
- Reads the OS mouse state (`SDL_GetMouseState`).

## Scenes

| Scene | Lane |
|---|---|
| `animal_demo_view` | host.pre |
| `animal_terrain_view` | host.pre |
| `animal_view` | host.pre |
| `animals_gait` | host.pre |
| `animals_test` | host.pre |
| `base` | host.pre |
| `devita_view` | host.pre |
| `forest` | host.pre |
| `forest_herds` | host.pre |
| `forest_herds_watch` | host.pre |
| `forest_torch` | host.pre |
| `forest_walk` | host.pre |
| `ik_walk_slope` | host.pre |
| `ik_walk_terrain` | host.pre |
| `player_deer` | host.pre |
| `player_fps` | host.pre |
| `player_horse` | host.pre |
| `player_vr` | host.pre |
| `rig_anim` | host.pre |
| `sandbox_view` | host.pre |
| `sphere_view` | host.pre |
| `sphere_view_heuristic` | host.pre |
| `tautavel_walk` | host.pre |
| `tautavel_walk_torch` | host.pre |
| `test_boxes_view` | host.pre |
| `vegetation_test` | host.pre |
| `vr_roller` | host.pre |
| `walker_demo_terrain_view` | host.pre |
| `walker_terrain_view` | host.pre |
| `walker_view` | host.pre |
| `wheel_view` | host.pre |

## Tests

- Indirectly by every capture with an `input` block (`tests/capture/base_interactive.capture.json`, `player_fps.capture.json`, ...)

## See also

- [docs/players.md](../../../docs/players.md)

