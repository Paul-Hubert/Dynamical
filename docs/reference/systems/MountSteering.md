# MountSteering

| | |
|---|---|
| Class | `dy::MountSteeringSys` (`src/logic/player/mount.h`, `src/logic/player/mount.cpp`) |
| Registered | `src/logic/player/mount.cpp` (`registerMounts`) — scope Host, needs renderer no |
| Params | none |
| Runs | host pre, after the input systems, `LookTurn` and `Mounting`, before `SteeredWalk` / `AnimalBotSteer` |

## Purpose

A riding player's walk axis, turned by the horizontal of its view, becomes the heading and speed asked of its animal.

## Behaviour

For each `Rider` + `PlayerView` with a valid mount that has `AnimalSteer`, `Mountable` and `Transform`:

1. `amount = min(|move|, 1)`. Under 0.1: `steer.speed = 0`, the heading stays the last one asked.
2. Direction = `move.x * right + move.y * forward` of the view yaw; `steer.yaw = atan2(-x, -z)`.
3. `steer.speed = (run ? max(run_speed, walk_speed) : walk_speed) * scale.y * amount`; `steer.run = run button`.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Rider` | component | R | view |
| `PlayerView` | component | R | view |
| `AnimalSteer` | component | W | try_get |
| `Mountable` | component | R | try_get |
| `Transform` | component | R | try_get |
| input components | component | R | try_get |

## Side effects

None.

## Interactions

`AnimalSteer` is read by `SteeredWalk` (kinematic animals) and `AnimalBotSteer` (the physical deer).

## Tests and scenes

`tests/unit/mount.cpp` MOUNT.3 (steers, run asks for the run, rider stays seated). Scenes `player_horse`, `player_deer`.
