---
title: "MountSteering"
kind: system
generated: tools/gen_reference.py
class: "MountSteeringSys"
scope: "Host"
---
# MountSteering
For a riding player, turns its walk axis along the view's yaw into the heading and speed of the animal's `AnimalSteer`.
| | |
|---|---|
| Kind | system |
| Class | `MountSteeringSys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/logic/player/mount.h:125`](../../../src/logic/player/mount.h#L125), [`src/logic/player/mount.cpp:380`](../../../src/logic/player/mount.cpp#L380) |

## Functionality

Each frame (src/logic/player/mount.cpp:380), for every `Rider` + `PlayerView` that rides a valid animal with `AnimalSteer`, `Mountable` and `Transform`: the movement axis comes from `playerInput()`, its length capped at 1. Under 0.1 the speed is set to 0 and the heading stays the last one asked. Otherwise the axis is turned by the view's yaw (as the legs walk: W where the player looks, S behind, A / D to the sides) and `AnimalSteer::yaw` = atan2(-x, -z) of it; `speed` = (`run_speed` with the run button, at least `walk_speed`; else `walk_speed`) x the animal's `Transform::scale.y` x the axis length; `run` = the run button. The view stays free: the animal turns to it.

## Lifecycle

### `tick`

Walk axis + view yaw -> AnimalSteer.

## Expected behaviour

- No input: AnimalSteer.speed is 0 and its yaw unchanged.
- The heading asked is within the view's yaw plus the axis' angle (MOUNT.3).
- speed = walk_speed (or run_speed with run) x scale x |axis|.

## Ordering

After `Mounting` and `LookTurn`, before `SteeredWalk` / `AnimalBotSteer` which act on the AnimalSteer. Used by `player_horse`, `player_deer`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Rider`](../components/Rider.md) | **R** (read) | view | mount |
| [`PlayerView`](../components/PlayerView.md) | **R** (read) | view | yaw |
| [`AnimalSteer`](../components/AnimalSteer.md) | **W** (write) | try_get | yaw, speed, run |
| [`Mountable`](../components/Mountable.md) | **R** (read) | try_get | walk_speed, run_speed |
| [`Transform`](../components/Transform.md) | **R** (read) | try_get | scale.y of the animal |
| [`ScriptedInput`](../components/ScriptedInput.md) | **R** (read) | try_get | movement axis, run; through `playerInput()` (src/logic/player/generic_input.cpp:48): `try_get` of the ScriptedInput, else the active device among MouseKeyboardInput, ControllersInput, VRPlayerInput used last |
| [`MouseKeyboardInput`](../components/MouseKeyboardInput.md) | **R** (read) | try_get | movement axis, run (via `playerInput`) |
| [`ControllersInput`](../components/ControllersInput.md) | **R** (read) | try_get | movement axis, run (via `playerInput`) |
| [`VRPlayerInput`](../components/VRPlayerInput.md) | **R** (read) | try_get | movement axis, run (via `playerInput`) |

## Context variables (read / write)

_None._

## Side effects

_None._

## Scenes

| Scene | Lane |
|---|---|
| `player_deer` | host.pre |
| `player_horse` | host.pre |

## Tests

- MOUNT.3 tests/unit/mount.cpp

## See also

- [docs/players.md](../../../docs/players.md)

