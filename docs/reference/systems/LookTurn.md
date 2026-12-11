---
title: "LookTurn"
kind: system
generated: tools/gen_reference.py
class: "LookTurnSys"
scope: "Host"
---
# LookTurn
Turns the `PlayerView` of players with a `LookTurn` by the view axis of their input (mouse motion, or a stick at a rate).
| | |
|---|---|
| Kind | system |
| Class | `LookTurnSys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/logic/player/player_systems.h:68`](../../../src/logic/player/player_systems.h#L68), [`src/logic/player/player_body.cpp:171`](../../../src/logic/player/player_body.cpp#L171) |

## Functionality

For every entity with `LookTurn` and `PlayerView` (src/logic/player/player_body.cpp:171) it asks `playerInput(reg, entity)` for the view axis. When the device reports a delta (`viewIsDelta()`: the mouse, radians already scaled by its sensitivity) the axis is the turn; otherwise (a stick, a scripted value) the turn is axis x `LookTurn::stick_speed` (3 rad/s) x dt. `yaw -= turn.x` (right turns clockwise seen from above, yaw 0 looks down -Z), `pitch += turn.y` clamped to +-1.55 rad.

## Lifecycle

### `tick`

View axis -> PlayerView.yaw / pitch.

## Expected behaviour

- Pitch never leaves [-1.55, 1.55] rad.
- A mouse turns by its motion independently of dt; a stick turns at stick_speed rad/s at full deflection.

## Ordering

After the input systems (`MouseKeyboardInput`, `ControllersInput`), before `Mounting`, `MountSteering`, `PlayerLegs`, `Hold` and `PlayerViewpoint` which read the view. Used by `player_fps`, `player_horse`, `player_deer`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`LookTurn`](../components/LookTurn.md) | **R** (read) | view | stick_speed |
| [`PlayerView`](../components/PlayerView.md) | **RW** (readwrite) | view | yaw, pitch |
| [`ScriptedInput`](../components/ScriptedInput.md) | **R** (read) | try_get | view axis, viewIsDelta; through `playerInput()` (src/logic/player/generic_input.cpp:48): `try_get` of the ScriptedInput, else the active device among MouseKeyboardInput, ControllersInput, VRPlayerInput used last |
| [`MouseKeyboardInput`](../components/MouseKeyboardInput.md) | **R** (read) | try_get | view axis, viewIsDelta (via `playerInput`) |
| [`ControllersInput`](../components/ControllersInput.md) | **R** (read) | try_get | view axis, viewIsDelta (via `playerInput`) |
| [`VRPlayerInput`](../components/VRPlayerInput.md) | **R** (read) | try_get | view axis, viewIsDelta (via `playerInput`) |

## Context variables (read / write)

_None._

## Side effects

_None._

## Scenes

| Scene | Lane |
|---|---|
| `player_deer` | host.pre |
| `player_fps` | host.pre |
| `player_horse` | host.pre |

## Tests

- MOUNT.* tests/unit/mount.cpp
- PLAYER.8 tests/unit/player.cpp

## See also

- [docs/players.md](../../../docs/players.md)

