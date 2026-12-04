# MouseKeyboardInput

`MouseKeyboardInputSys` · [`src/view/player_input.cpp`](../../../src/view/player_input.cpp) · scope Host · renderer yes · folder `src/view`

The viewer's keyboard and mouse for the physical FPS player: copies which keys are down (by their place on the keyboard), the mouse's motion, its buttons and wheel into the `MouseKeyboardInput` component of every `DesktopView` player. What they mean is the component's to say (`getMovementAxis`, `getViewAxis`, ...). Left alt frees the mouse for the menus and takes it back.

## Behaviour

**tick.**
1. Reads the `Input` context variable; adds `dt` to its play clock.
2. When `Input::on[CURSOR]` is set (left alt), clears it and toggles `captured`. Sets SDL's relative mouse mode to `captured`; sets ImGui's `ImGuiConfigFlags_NoMouse` while captured (the menus do not get a captured mouse's clicks), clears it otherwise.
3. Keys are read only when ImGui does not want the keyboard.
4. For each entity with `DesktopView` and `MouseKeyboardInput`: clears the keys, then sets W, S, D, A, Space, LeftShift, E from `Input` actions FORWARD, BACKWARD, RIGHT, LEFT, UP, SPRINT, INTERACT (`InputSys` maps scancodes, so the keys are physical places); `captured`; `mouse = Input::mouseDelta`; `left`, `right` = the raw buttons; `wheel = mouseWheel.y`. `last_action` = now when a key is down, or, captured, the mouse moved, a button is down or the wheel turned.

**finish.** Clears the ImGui flag, turns relative mouse mode off.

## Parameters

None. Per player, on the component: `sensitivity` 0.0025 rad per count.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [DesktopView](../components/DesktopView.md) | read | tick | which player |
| [MouseKeyboardInput](../components/MouseKeyboardInput.md) | write | tick | device state |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [Input](../components/Input.md) | readwrite | tick | actions, mouse; clears `on[CURSOR]` |

## Side effects

- SDL relative mouse mode (cursor hidden and captured) every frame; released in finish.
- ImGui `NoMouse` config flag.

## Order and dependencies

- After `Input` (fills `Input`) and `UI`; before `LookTurn`, `Mounting`, `MountSteering`, `PlayerLegs`, `Hold`.
- Registered in `src/view/register_view.cpp`, needs the renderer.
- Scenes: `player_fps`, `player_horse`, `player_deer`.

## Tests

None run the system (tests register a stub under its name). `MOUNT.1` in `tests/unit/mount.cpp` checks the component's answers.
