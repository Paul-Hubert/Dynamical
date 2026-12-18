---
title: "AnimalBotSteer"
kind: system
generated: tools/gen_reference.py
class: "AnimalBotSteerSys"
scope: "Host"
---
# AnimalBotSteer

Host side of a physical animal: makes one `AnimalBotProxy` entity per world with an `AnimalBot` (Transform + AnimalPose of the ragdoll), and turns the proxy's `AnimalSteer` into the bot's `WalkCommand` within its trained ranges.

| | |
|---|---|
| Kind | system |
| Class | `AnimalBotSteerSys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/logic/animals/steer.h:74`](../../../src/logic/animals/steer.h#L74), [`src/logic/animals/steer.cpp:149`](../../../src/logic/animals/steer.cpp#L149), [`src/logic/animals/steer.cpp:159`](../../../src/logic/animals/steer.cpp#L159), [`src/logic/animals/steer.cpp:238`](../../../src/logic/animals/steer.cpp#L238) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `free` | string | "stand" | without a rider: `stand` (the command is held at zero speed) or `wander` (the task's own draws, as in training) |

## Functionality

`tick` (src/logic/animals/steer.cpp:159) does nothing without the `Worlds` context variable. For every world whose registry has a built, dynamic `AnimalBot`: the slowest trained speed (`ranges.speed[0] x walk_speed`) and fastest (`run_speed[1] x run_speed` when the ranges and the body run, else `speed[1] x walk_speed`).

The first time (or when the entity was destroyed) it creates a host entity with `Transform` and `AnimalBotProxy` (world index, species index in the library via `animalLibrary(reg)` which loads the library on first use, walk and top speed), and, when the library has the species, its skeleton (`animalBodyBind`) and an `AnimalPose`.

Every tick the proxy's `Transform` is the animal's model space where its trunk stands: upright, rotated about Y by the trunk's heading (relative to its spawn rotation), positioned so that the trunk's spawn position lands on the trunk. With a skeleton, `skeletonFromSegments` gives the joints from the segment poses, expressed in that model space into `AnimalPose::world` (for whatever rides on a joint: the saddle of `Mountables`).

The command: if the proxy has an `AnimalSteer`, or `free` is `stand`, the speed is the steer's (0 without one) clamped to the fastest, raised to the slowest when over 0.05 m/s (no order between standing and the slowest walk was trained), else 0; with a steer and a speed the turn is `1.5 x heading error / speed`, clamped to the tightest trained turn (`radius[0]` or `run_radius[0]` lengths when the speed is a run, at least 0.5); it writes `wanted_speed`, `wanted_turn` and `until = +inf` (the task's draws stop; `AnimalTask` keeps easing speed and turn and integrating the heading). With `wander` and no steer, a command held at `until = inf` is released (`until = time`) so the task draws again.

`finish` (src/logic/animals/steer.cpp:238) destroys the proxies (with their `Transform`, `AnimalPose` and any `AnimalSteer` a rider left on them).

Scene: `player_deer` (after `WorldStepper`, with `AnimalAgentView` drawing the skin and `Mountables` / `Mounting` / `MountSteering` making the rider).

## Lifecycle

### `preinit`

Creates the storages of AnimalSteer, AnimalBotProxy, Transform.

### `tick`

Proxy per world, its transform and pose, command from its steer.

### `finish`

Destroys the proxy entities.

## Expected behaviour

- One proxy per world with a dynamic built `AnimalBot`; none for kinematic bots.
- A steered command never asks less than the slowest trained walk or more than the fastest trained speed, and never turns tighter than trained.

## Ordering

After `WorldStepper` (the world's state of this frame); the proxy's `AnimalSteer` is written by `MountSteering`; `Mountables` and `RiderSeat` read the proxy's Transform and AnimalPose.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`AnimalBotProxy`](../components/AnimalBotProxy.md) | **W** (write) | create_entity, emplace, destroy_entity | one per world |
| [`Transform`](../components/Transform.md) | **W** (write) | emplace, get, destroy_entity | the animal's model space |
| [`AnimalPose`](../components/AnimalPose.md) | **W** (write) | emplace, get, destroy_entity | `world`: the joints from the ragdoll's segments |
| [`AnimalSteer`](../components/AnimalSteer.md) | **R** (read) | try_get | heading and speed asked by the rider |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Worlds`](../components/Worlds.md) | **R** (read) | find | the scene's world registries |
| [`AnimalBot`](../components/AnimalBot.md) | **RW** (readwrite) | find | in each world's registry: reads segments, body, ranges; writes `command.wanted_speed`, `wanted_turn`, `until` |
| [`AnimalLibrary`](../components/AnimalLibrary.md) | **RW** (readwrite) | find, emplace | `animalLibrary(reg)` (find, else emplace and load): `find(species id)` for the index, `species(index)` loads and caches the species |

## Side effects

- Creates and destroys host entities.
- May load the animal library and species files from disk.
- Writes into another registry (the worlds').

## Scenes

| Scene | Lane |
|---|---|
| `player_deer` | host.pre |

## See also

- [docs/players.md](../../players.md)
- [docs/physical-agents/reports/animal-agents.md](../../physical-agents/reports/animal-agents.md)

