# ControllersInput

| | |
|---|---|
| Class | `dy::ControllersInputSys` (`src/view/player_input.h`, `src/view/player_input.cpp`) |
| Registered | `src/view/register_view.cpp` — scope Host, needs renderer yes |
| Params | none |
| Runs | host pre, before the player systems; scenes `player_fps`, `player_horse`, `player_deer` |

## Purpose

The first SDL gamepad to the `ControllersInput` component of each `DesktopView` player: sticks, triggers, A, X, the
left shoulder and the d-pad.

## Behaviour

- **preinit**: unless `RunArgs::deterministic()` (captures and probes are the same with a gamepad on the desk),
  `SDL_InitSubSystem(SDL_INIT_GAMECONTROLLER)`; `started` when it succeeds.
- **tick**:
  1. `time += dt`. When started: closes a detached pad; without a pad, once a second scans `SDL_NumJoysticks()` and
     opens the first game controller.
  2. For each `DesktopView` + `ControllersInput`: `connected = pad != null`; without a pad nothing else is written.
     Otherwise: `left_stick`, `right_stick` (y negated: SDL is positive down), triggers in 0..1, `a`, `x`,
     `left_shoulder`, `dpad` = +1 on a new up press, -1 on a new down press (edges, shared by all entities through
     `was_up` / `was_down`), `last_action = time` when anything is pressed, pushed or moved.
- **finish**: closes the pad and quits the subsystem.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `RunArgs` | context | R | `ctx().find` in preinit |
| `DesktopView` | tag | R | `view` |
| `ControllersInput` | component | RW | `view`; fields written, `getMovementAxis` / `getViewAxis` read |

## Side effects

- SDL game controller subsystem, an open controller handle.

## Interactions

- Read by the player systems through `playerInput()`.

## Tests and scenes

No automated test (CLAUDE.md: not run with a gamepad yet).
