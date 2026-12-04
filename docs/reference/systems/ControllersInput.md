# ControllersInput

`ControllersInputSys` · [`src/view/player_input.cpp`](../../../src/view/player_input.cpp) · scope Host · renderer yes · folder `src/view`

The viewer's gamepad for the physical FPS player: opens the first game controller SDL finds and copies its sticks, triggers, A, X, left shoulder and d-pad presses into the `ControllersInput` of every `DesktopView` player.

## Behaviour

**preinit.** In a deterministic run (`RunArgs::deterministic()`, a fixed frame time: captures and probes), does nothing, so results are the same with or without a pad on the desk. Otherwise initialises SDL's game controller subsystem.

**tick.**
1. Adds `dt` to its clock. With the subsystem started: closes a pad that was detached; while there is none, looks for one every second (`SDL_IsGameController`, opens the first).
2. For each entity with `DesktopView` and `ControllersInput`: `connected` = a pad is open; without one, nothing else is written (the component answers nothing while not connected). With one:
   - `left_stick` / `right_stick` from the axes / 32767, y negated (SDL's are positive down);
   - `left_trigger`, `right_trigger` from the trigger axes;
   - `a`, `x`, `left_shoulder` buttons;
   - `dpad` = +1 on the frame d-pad up is pressed, -1 on the frame down is pressed (edges kept by the system);
   - `last_action` = now when a stick is out of its dead zone, a button is down, a trigger past 0.5, or the d-pad held.

**finish.** Closes the pad, quits the subsystem.

## Parameters

None. Per player, on the component: `deadzone` 0.2.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [DesktopView](../components/DesktopView.md) | read | tick | which player |
| [ControllersInput](../components/ControllersInput.md) | write | tick | device state |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [RunArgs](../components/RunArgs.md) | read | preinit | deterministic runs open no pad |

## Side effects

- SDL game controller subsystem init / quit; opens and closes a game controller.

## Order and dependencies

- Before `LookTurn`, `Mounting`, `MountSteering`, `PlayerLegs`, `Hold`.
- Registered in `src/view/register_view.cpp`, needs the renderer.
- Scenes: `player_fps`, `player_horse`, `player_deer`.

## Tests

None run the system (stub in the tests). `MOUNT.1` in `tests/unit/mount.cpp` checks the component (dead zone, device used last). Not run with a real gamepad yet.
