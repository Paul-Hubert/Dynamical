# Input

| | |
|---|---|
| Class | `dy::InputSys` (`src/view/systems/input.h`, `src/view/systems/input.cpp`) |
| Registered | `src/view/register_view.cpp` — scope Host, needs renderer yes |
| Params | none (`systemInfo<InputSys>`: the constructor takes only the registry) |
| Runs | host pre, first of the list in every viewer scene (`common/desktop.json` and all `*_view`, `base`, `forest*`, `player_*` scenes) |

## Purpose

Turns the SDL event queue of the desktop window into the `Input` context variable: key actions, mouse buttons,
clicks, motion, wheel, text, window focus and visibility, and the quit request. Every other desktop system reads
`Input` instead of SDL.

## Behaviour

- **Constructor**: `reg.ctx().emplace<Input>()`. The variable exists as soon as the system set is built, before any
  `preinit`. `Game::start` takes `reg.ctx().get<Input>()` after `init`, so a scene run by `dynamical` without
  `Input` in its host list fails there.
- **tick**, step by step:
  1. Clears the per-frame fields: `leftClick`, `rightClick`, `middleClick` = false, `mouseWheel` and `mouseDelta` = 0.
     The held state (`on` bits, `mouseLeft`...) is kept.
  2. Reads the `Context*` context variable (the window handle `ctx.win`).
  3. Drains `SDL_PollEvent`:
     - `SDL_WINDOWEVENT_RESIZED` sets `on[RESIZE]` (nothing in the engine reads or clears it at present);
       `FOCUS_GAINED` / `FOCUS_LOST` set `focused`; `RESTORED` / `MINIMIZED` set `window_showing`
       (`ClassicRender` reads it to skip the desktop frame while minimised).
     - `SDL_QUIT` or the Escape key down sets `on[EXIT]` (the main loop of `Game::start` reads and clears it).
     - Other key down / up events go through the static `actionMap` by **scancode** (place on the keyboard):
       W FORWARD, S BACKWARD, A LEFT, D RIGHT, P PAUSE, Space UP, left Ctrl DOWN, left Shift SPRINT, R VR_RIG,
       E INTERACT, left Alt CURSOR, M MENU, K DEBUG, Backspace BACKSPACE, arrows ROTATE_LEFT / ROTATE_RIGHT /
       ANGLE_UP / ANGLE_DOWN, Tab TAB. The bit is set on down and cleared on up. Unmapped keys are ignored.
     - Mouse buttons set `mouseLeft/Right/Middle` and `leftDown/rightDown/middleDown` to the button state, and the
       `*Click` flag on a press.
     - `SDL_MOUSEMOTION` accumulates `xrel, yrel` into `mouseDelta` (works in relative mouse mode).
     - `SDL_MOUSEWHEEL` stores the last event's `x, y` in `mouseWheel` (not summed).
     - `SDL_TEXTINPUT` copies the UTF-8 text into `text` (consumed by `UI`).
  4. `SDL_GetWindowSize` into `screenSize`.
  5. While `focused`, `SDL_GetMouseState` into `mousePos`.
- No `preinit`, `init` or `finish`; the destructor does nothing.

Invariants and edge cases: the action bits stay set while a key is held, so systems that want an edge clear the bit
themselves (`Time` clears PAUSE, `PlayerControl` VR_RIG, `MouseKeyboardInput` CURSOR). A capture script's scripted
input (`Capture::sendInput`) pushes SDL events before the systems tick, so this system sees it as real input.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Input` | context | RW | `ctx().emplace` in the constructor, `ctx().get` every tick |
| `Context` | context | R | `ctx().get<Context*>()`: the SDL window |

## Side effects

- Consumes the whole SDL event queue each frame (no other system may poll SDL events).
- Calls `SDL_GetWindowSize`, `SDL_GetMouseState`.

## Interactions

- Must run before `UI` (which feeds ImGui from `Input` and may clear the `*Down` / `*Click` flags) and before every
  system that reads `Input` (`Time`, `PlayerControl`, `BoxThrower`, `MouseKeyboardInput`, `DesktopRoller`, `DebugMenu`).
- `Game::start` ends the loop on `on[EXIT]`; `CameraWalk` (with `exit`) sets the bit itself.

## Tests and scenes

No unit test (needs a window). Covered by the capture checks that script input: "P1 check: scripted input flies the
camera, throws a box and toggles the grass" (`tests/capture/base_interactive.capture.json`) and "P2 check: scripted
clicks pause and single-step WorldStepper" (`tests/capture/worlds_stepper.capture.json`). `tests/unit/base_scene.cpp`
(T2.4) checks it is in the base system list.
