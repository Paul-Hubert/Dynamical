---
title: "MouseKeyboardInput"
kind: system
generated: tools/gen_reference.py
class: "MouseKeyboardInputSys"
scope: "Host"
---
# MouseKeyboardInput
Copies the keyboard and mouse state of `Input` into the `MouseKeyboardInput` component of the `DesktopView` player, and captures the mouse (left Alt toggles).
| | |
|---|---|
| Kind | system |
| Class | `MouseKeyboardInputSys` |
| Scope | Host |
| Needs renderer | yes |
| Sources | [`src/view/player_input.h:15`](../../../src/view/player_input.h#L15), [`src/view/player_input.cpp:18`](../../../src/view/player_input.cpp#L18), [`src/view/player_input.cpp:61`](../../../src/view/player_input.cpp#L61) |

## Functionality

The viewer's side of the physical players (docs/players.md): the component interprets the keys, this system only fills it.

`tick` (`player_input.cpp:18`):

1. on the `Input::CURSOR` bit (left Alt) clears it and toggles `captured` (initially true);
2. sets SDL relative mouse mode to `captured`, and while captured sets ImGui's `NoMouse` config flag so the menus do not take the clicks of a captured mouse (cleared otherwise);
3. for every entity with `DesktopView` and `MouseKeyboardInput`: resets `keys`, and unless ImGui wants the keyboard sets the physical keys W, S, D, A, Space, LeftShift, E from Input's FORWARD, BACKWARD, RIGHT, LEFT, UP, SPRINT, INTERACT bits (InputSys maps scancodes, so these are key positions); copies `captured`, `mouse` = `Input::mouseDelta`, the raw buttons `left`/`right` (`mouseLeft`/`mouseRight`, not UI-filtered), `wheel` = `mouseWheel.y`; sets `last_action` to the system's running time when a key is down or, while captured, the mouse moved, a button is down or the wheel turned (so `playerInput()` picks the device used last).

`finish` (`player_input.cpp:61`) clears the ImGui `NoMouse` flag and turns relative mouse mode off.

## Lifecycle

### `tick`

Mouse capture toggle; fills `MouseKeyboardInput` of the DesktopView players.

### `finish`

Releases the mouse.

## Expected behaviour

- Left Alt toggles mouse capture; while captured ImGui ignores the mouse.
- No keys are reported while ImGui wants the keyboard.

## Ordering

After `Input` and `UI`, before the player systems that read the input (`PlayerView`, `PlayerLegs`, `Holder`, `Mounting`, ...). Scenes: `player_fps`, `player_horse`, `player_deer`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`DesktopView`](../components/DesktopView.md) | **R** (read) | view | Filter: the player that the window's devices drive. |
| [`MouseKeyboardInput`](../components/MouseKeyboardInput.md) | **W** (write) | view | `keys`, `captured`, `mouse`, `left`, `right`, `wheel`, `last_action`. |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Input`](../components/Input.md) | **RW** (readwrite) | get | Reads action bits, mouse delta, raw buttons, wheel; clears `CURSOR`. |

## Side effects

- Toggles SDL relative mouse mode and ImGui's `NoMouse` flag (global).

## Scenes

| Scene | Lane |
|---|---|
| `player_deer` | host.pre |
| `player_fps` | host.pre |
| `player_horse` | host.pre |

## Tests

- `MOUNT.1` (`tests/unit/mount.cpp`, component side); `tests/capture/player_fps.capture.json`, `player_horse.capture.json`, `player_deer.capture.json`

## See also

- [docs/players.md](../../../docs/players.md)

