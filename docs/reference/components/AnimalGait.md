---
title: "AnimalGait"
kind: component
generated: tools/gen_reference.py
header: "src/logic/animals/gait.h:88"
registered_as: ""
---
# AnimalGait

On an animal that walks procedurally whenever it plays a walk, trot or run clip: the style of its walk and the state of its feet.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/animals/gait.h:88`](../../../src/logic/animals/gait.h#L88) |

## Description

`AnimalGait` (the system) reads how the entity's `Transform` moves and makes the pose: the clip in place, bent along the curve of the path, feet planted through leg IK, the clip's rate matching the ground speed. `style` is a `GaitStyle` (src/logic/animals/gait.h:59), the 17 parameters of a way of walking: `stride` (1, step length vs the clip's), `step_height` (1, foot lift vs the clip's), `clearance` (0 m, minimum lift), `soft_depth` (0 m, how deep feet sink), `sink_time` (0.12 s), `exit_vertical` (0.8), `entry_vertical` (0.5), `exit_part` (0.3), `body_sink` (0.7 of soft_depth), `crouch` (0 m), `spread` (0 m, feet further out), `bend` (1, follows the path's arc), `max_bend` (40 deg between hind and fore legs), `head_lead` (0.6), `bank` (0.5 of the balancing lean), `turn_step` (1), `ik` (1: feet planted; 0: the clip as it is). `GaitStyle::parse` reads them from JSON (the `style` params of `Herds`/`AnimalWalkers`, demonstration ranges), `names()`/`values()` give the fixed order demonstrations are labelled with.

All other fields are written by the system. World positions are metres.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `style` | `GaitStyle` | GaitStyle{} | the way of walking (see description); replaced by `GaitStyleOverride` when that is on |
| `feet` | `std::vector<AnimalGait::Foot>` | empty | per leg of the gait model: `planted`, `placed`, `position` (world: where planted or where it left), `target` (world: where it will land), `now` (world: the foot joint), `ground` (height under it), `since` (seconds since landing) |
| `model` | `int` | -1 | clip index the gait model came from; -1: no gait this frame |
| `weight` | `float` | 0 | 0: the clip, 1: the procedural walk (ramps over 0.3 s) |
| `phase` | `float` | 0 | 0..1 in the cycle |
| `period` | `float` | 0 | seconds of a cycle now: the clip's stretched to the speed |
| `speed` | `float` | 0 | m/s along the heading, measured |
| `turn` | `float` | 0 | rad/s, measured |
| `bend` | `float` | 0 | radians between the hind and fore legs |
| `drop` | `float` | 0 | metres (model space) the body came down for its legs to reach |
| `last_position` | `glm::vec3` | 0 | Transform position at the last call |
| `last_yaw` | `float` | 0 | heading at the last call |
| `started` | `bool` | false | false: feet are re-placed under the body at the next call |

## Lifecycle

Emplaced by `Herds` (with `procedural`), `AnimalWalkers` (with `procedural`) and `MountSpawn`; destroyed with the entity. Its presence tells `Herds` and `SteeredWalk` not to set the clip rate themselves.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [SteeredWalk](../systems/SteeredWalk.md) |
| **W** write | [AnimalWalkers](../systems/AnimalWalkers.md), [MountSpawn](../systems/MountSpawn.md) |
| **RW** readwrite | [AnimalGait](../systems/AnimalGait.md), [Herds](../systems/Herds.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AnimalGait](../systems/AnimalGait.md) | system | Host | **RW** | view | `style` (overwritten by the override when on), feet and every state field written by the system |
| [AnimalWalkers](../systems/AnimalWalkers.md) | system | Host | **W** | emplace | emplaced with the `style` when `procedural` |
| [Herds](../systems/Herds.md) | system | Host | **RW** | emplace, all_of, destroy_entity | emplaced with the style when `procedural`; its presence means the rate is left to AnimalGait |
| [MountSpawn](../systems/MountSpawn.md) | system | Host | **W** | emplace | default |
| [SteeredWalk](../systems/SteeredWalk.md) | system | Host | **R** | all_of | with it the procedural walk sets the clip rate |

## Side effects of those systems

### [AnimalGait](../systems/AnimalGait.md)

- Logs the result of each gait analysis once per species and clip (`Gait : <id> / <clip> : n legs ...` or why there is no procedural walk)
- Allocates a `TerrainField` with its own `MarchingCubes` mesher, or a `PlaneField`, when the context has no ground field

### [AnimalWalkers](../systems/AnimalWalkers.md)

- Creates one entity per walker at init (never destroyed by the system)
- Logs each walker (species, clip, speed, radius, position) and warnings for unknown or walkless ids
- Moves the desktop camera

### [Herds](../systems/Herds.md)

- Creates and destroys animal entities as herds stream in and out around the viewer; destroys them all in finish
- Reads `resources/<definition>` (JSON) at init
- Deterministic per-cell PCG random draws seeded by `seed` and the cell
- Logs the definition summary (info), each spawned herd (debug), warnings for unusable members, errors for a bad definition

### [MountSpawn](../systems/MountSpawn.md)

- Creates `count` animal entities
- May load the animal library from disk
- Logs a warning when the species is missing
- Reads `./resources/mclookup.bin` when it builds a `TerrainField` (new `MarchingCubes`)

### [SteeredWalk](../systems/SteeredWalk.md)

- May load species files through `AnimalLibrary::species`.

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/logic/player/mount.cpp:527`](../../../src/logic/player/mount.cpp#L527) | **W** | `MountSpawn` emplaces it on the mounts at the spawn |
| [`src/logic/animals/gait_walk.h:65`](../../../src/logic/animals/gait_walk.h#L65) | **RW** | `GaitWalk` holds one outside any registry (bodies, demonstrations, tests) |

