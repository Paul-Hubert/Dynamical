---
title: "ControllersInput"
kind: system
generated: tools/gen_reference.py
class: "ControllersInputSys"
scope: "Host"
---
# ControllersInput
Reads the first SDL gamepad into the `ControllersInput` component of the `DesktopView` player (sticks, triggers, A, X, left shoulder, d-pad edges).
| | |
|---|---|
| Kind | system |
| Class | `ControllersInputSys` |
| Scope | Host |
| Needs renderer | yes |
| Sources | [`src/view/player_input.h:29`](../../../src/view/player_input.h#L29), [`src/view/player_input.cpp:68`](../../../src/view/player_input.cpp#L68), [`src/view/player_input.cpp:75`](../../../src/view/player_input.cpp#L75), [`src/view/player_input.cpp:120`](../../../src/view/player_input.cpp#L120) |

## Functionality

`preinit` (`player_input.cpp:68`) initialises SDL's game controller subsystem, except under `RunArgs::deterministic()` (captures and probes behave the same with or without a gamepad on the desk).

`tick` (`player_input.cpp:75`): when started, closes a detached pad and, while there is none, looks for the first SDL game controller once a second. Then, for every entity with `DesktopView` and `ControllersInput`: `connected` = a pad is open (nothing else is written without one); sticks with Y flipped to positive up, triggers, A, X, left shoulder as levels; `dpad` = +1 on the frame the d-pad up is pressed, -1 for down (edges); `last_action` = running time when anything is used (stick/view axes, buttons, a trigger past 0.5, d-pad).

`finish` closes the pad and quits the subsystem.

## Lifecycle

### `preinit`

Starts SDL's game controller subsystem (not in captures).

### `tick`

Opens/closes the pad; fills `ControllersInput`.

### `finish`

Closes the pad, quits the subsystem.

## Expected behaviour

- Under captures/probes no gamepad is ever opened (`connected` false).
- `dpad` is non-zero only on the frame of a press.

## Ordering

After `Input`, before the player systems. Scenes: `player_fps`, `player_horse`, `player_deer`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`DesktopView`](../components/DesktopView.md) | **R** (read) | view | Filter. |
| [`ControllersInput`](../components/ControllersInput.md) | **RW** (readwrite) | view | Writes `connected`, sticks, triggers, buttons, `dpad`, `last_action`; calls `getMovementAxis`/`getViewAxis` on it. |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`RunArgs`](../components/RunArgs.md) | **R** (read) | find | `deterministic()`. |

## Side effects

- SDL game controller subsystem init/quit; opens the device.

## Scenes

| Scene | Lane |
|---|---|
| `player_deer` | host.pre |
| `player_fps` | host.pre |
| `player_horse` | host.pre |

## Tests

- `MOUNT.1` (`tests/unit/mount.cpp`, component side). Not run with a real gamepad.

## See also

- [docs/players.md](../../../docs/players.md)

