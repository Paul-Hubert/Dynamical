---
title: "SteeredWalk"
kind: component
generated: tools/gen_reference.py
header: "src/logic/animals/steer.h:33"
registered_as: ""
---
# SteeredWalk

The walk over the ground of a steered kinematic animal.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/animals/steer.h:33`](../../../src/logic/animals/steer.h#L33) |

## Description

Written by `SteeredWalk`; stays until the animal has come to a halt (speed < 0.02 m/s) after its `AnimalSteer` went. `HerdSys` does not touch an animal that has one.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `walker` | `AnimalWalker` | path Free | speed (m/s), turn (rad/m), yaw, height, pitch of the walk |
| `acceleration` | `float` | 0 | m/s^2: the speed is eased to the one asked, its change too |
| `yaw_rate` | `float` | 0 | rad/s |
| `walk_speed` | `float` | 0 | m/s: the last walk speed asked |
| `running` | `bool` | false | it plays its run |

## Lifecycle

Emplaced by `SteeredWalk` for an entity with AnimalSteer + Transform (no AnimalBotProxy); removed by it when unsteered and halted.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [Herds](../systems/Herds.md) |
| **RW** readwrite | [SteeredWalk](../systems/SteeredWalk.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Herds](../systems/Herds.md) | system | Host | **R** | all_of | same test as AnimalSteer |
| [SteeredWalk](../systems/SteeredWalk.md) | system | Host | **RW** | view, emplace, remove | the walk state of each steered animal |

## Side effects of those systems

### [Herds](../systems/Herds.md)

- Creates and destroys animal entities as herds stream in and out around the viewer; destroys them all in finish
- Reads `resources/<definition>` (JSON) at init
- Deterministic per-cell PCG random draws seeded by `seed` and the cell
- Logs the definition summary (info), each spawned herd (debug), warnings for unusable members, errors for a bad definition

### [SteeredWalk](../systems/SteeredWalk.md)

- May load species files through `AnimalLibrary::species`.

