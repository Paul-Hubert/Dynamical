---
title: "AnimalSteer"
kind: component
generated: tools/gen_reference.py
header: "src/logic/animals/steer.h:24"
registered_as: ""
---
# AnimalSteer

What someone (a rider) asks of an animal: a heading, a speed and whether to run.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/animals/steer.h:24`](../../../src/logic/animals/steer.h#L24) |

## Description

Knows nothing of who asks nor of how the animal walks. While an animal has one, `HerdSys` lets go of it; kinematic animals are walked by `SteeredWalk`, the physical one of a world through its `AnimalBotProxy` by `AnimalBotSteer`.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `yaw` | `float` | 0 | heading asked, radians about +Y (0 looks down -Z) |
| `speed` | `float` | 0 | m/s along it; 0 stands |
| `run` | `bool` | false | play the run clip (kinematic animals); a physical animal knows speeds alone |

## Lifecycle

Emplaced (`emplace_or_replace`) by `Mounting` when a rider gets on, written each frame by `MountSteering`, removed by `Mounting` when the rider gets off or the seat is lost.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [AnimalBotSteer](../systems/AnimalBotSteer.md), [Herds](../systems/Herds.md), [SteeredWalk](../systems/SteeredWalk.md) |
| **W** write | [MountSteering](../systems/MountSteering.md), [Mounting](../systems/Mounting.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AnimalBotSteer](../systems/AnimalBotSteer.md) | system | Host | **R** | try_get | heading and speed asked by the rider |
| [Herds](../systems/Herds.md) | system | Host | **R** | all_of | `any_of<AnimalSteer, SteeredWalk>`: the member is steered by someone else (a rider) |
| [MountSteering](../systems/MountSteering.md) | system | Host | **W** | try_get | yaw, speed, run |
| [Mounting](../systems/Mounting.md) | system | Host | **W** | emplace_or_replace, remove | yaw = heading, speed 0 on mounting; removed on dismount |
| [SteeredWalk](../systems/SteeredWalk.md) | system | Host | **R** | view, try_get | heading, speed, run asked |

## Side effects of those systems

### [AnimalBotSteer](../systems/AnimalBotSteer.md)

- Creates and destroys host entities.
- May load the animal library and species files from disk.
- Writes into another registry (the worlds').

### [Herds](../systems/Herds.md)

- Creates and destroys animal entities as herds stream in and out around the viewer; destroys them all in finish
- Reads `resources/<definition>` (JSON) at init
- Deterministic per-cell PCG random draws seeded by `seed` and the cell
- Logs the definition summary (info), each spawned herd (debug), warnings for unusable members, errors for a bad definition

### [MountSteering](../systems/MountSteering.md)

_None._

### [Mounting](../systems/Mounting.md)

- Shape queries
- Changes the collision group of the animal's collider body
- Sets the player body's velocity when hopping off

### [SteeredWalk](../systems/SteeredWalk.md)

- May load species files through `AnimalLibrary::species`.

