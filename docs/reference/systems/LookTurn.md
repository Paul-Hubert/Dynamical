# LookTurn

`LookTurnSys` · [`src/logic/player/player_body.cpp`](../../../src/logic/player/player_body.cpp) · scope Host · renderer no · folder [src/logic/player](../folders/src/logic/player/README.md)

Turns the view of desktop players (Unity's `LookTurn`): the input's view axis changes `PlayerView` yaw and pitch, by the mouse's motion or at a rate for a stick.

## Behaviour

**tick.** For each entity with `LookTurn` and `PlayerView`:
1. `input = playerInput(reg, entity)`.
2. `turn = input.getViewAxis()` when `viewIsDelta()` (a mouse: radians this frame), else `getViewAxis() x stick_speed x dt`.
3. `yaw -= turn.x` (right turns clockwise seen from above), `pitch = clamp(pitch + turn.y, -1.55, 1.55)` rad.

A player without any active input gets a null input and does not turn. VR players have no `LookTurn`: `VRBody` sets their view from the head.

## Parameters

None. The rate is `LookTurn::stick_speed` (3 rad/s at full deflection).

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [LookTurn](../components/LookTurn.md) | read | tick | `stick_speed` |
| [PlayerView](../components/PlayerView.md) | readwrite | tick | yaw and pitch |
| [ScriptedInput](../components/ScriptedInput.md), [MouseKeyboardInput](../components/MouseKeyboardInput.md), [ControllersInput](../components/ControllersInput.md), [VRPlayerInput](../components/VRPlayerInput.md) | read | tick | view axis, through `playerInput()` |

## Context variables

None.

## Side effects

None.

## Order and dependencies

- After the device systems (`MouseKeyboardInput`, `ControllersInput`) that fill the input components.
- Before `PlayerLegs` (walk heading), `Hold`, `MountSteering`, `PlayerViewpoint`, which read the view.
- Scenes: `player_fps`, `player_horse`, `player_deer`.

## Tests

Runs in the `PlayerWorld` fixture of `tests/unit/player.cpp` and the `RidingWorld` fixture of `tests/unit/mount.cpp`, but no test drives its view axis: the tests write `PlayerView::yaw` themselves (`PLAYER.2`, `PLAYER.8`, `MOUNT.3`, `MOUNT.4`). Captures `player_fps`, `player_horse`, `player_deer` run it.
