---
title: "AnimalWalker"
kind: component
generated: tools/gen_reference.py
header: "src/logic/animals/gait_scene.h:21"
registered_as: ""
---
# AnimalWalker

An animal that walks a path of its own (straight, circle, figure of eight, weave, or free), moved over the ground by `stepWalker`.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/animals/gait_scene.h:21`](../../../src/logic/animals/gait_scene.h#L21) |

## Description

`stepWalker(walker, transform, length, sole, ground, dt)` (src/logic/animals/gait_scene.cpp:52) turns the yaw by `walkerCurvature` x distance, moves along the heading at `speed`, sets the height to the mean of the ground under the animal and 0.3 lengths ahead and behind, the pitch to the slope between them (eased), and writes the `Transform`. `walkerCurvature` (src/logic/animals/gait_scene.cpp:39): Straight 0, Circle 1/r, Eight +1/r then -1/r every 2 pi r metres, Weave sin(travelled / 1.5 r) / r, Free `turn`. Also embedded in `SteeredWalk` (Free path) and `GaitWalk`.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `path` | `AnimalWalker::Path` | Circle | Straight, Circle, Eight, Weave, Free (turn set by whoever drives it) |
| `speed` | `float` | 1 | m/s |
| `radius` | `float` | 4 | metres: of the circle, of each loop of the eight, of the bends of the weave |
| `turn` | `float` | 0 | radians per metre, to the left (Free) |
| `yaw` | `float` | 0 | heading, radians about +Y (0 looks down -Z); taken from the Transform on the first step |
| `travelled` | `float` | 0 | metres |
| `height` | `float` | 0 | ground height under the animal (world y) |
| `pitch` | `float` | 0 | radians, the slope it leans with |
| `placed` | `bool` | false | false until the first step |

## Lifecycle

Emplaced by `AnimalWalkers` at init; lives as long as the entity.

## Systems that touch it

| | Systems |
|---|---|
| **RW** readwrite | [AnimalWalkers](../systems/AnimalWalkers.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AnimalWalkers](../systems/AnimalWalkers.md) | system | Host | **RW** | emplace, view | emplaced at init; yaw, travelled, height, pitch, placed updated by `stepWalker` |

## Side effects of those systems

### [AnimalWalkers](../systems/AnimalWalkers.md)

- Creates one entity per walker at init (never destroyed by the system)
- Logs each walker (species, clip, speed, radius, position) and warnings for unknown or walkless ids
- Moves the desktop camera

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/logic/animals/steer.cpp:100`](../../../src/logic/animals/steer.cpp#L100) | **RW** | `SteeredWalk::walker` (a Free walker) stepped by SteeredWalk |
| [`src/logic/animals/gait_dataset.cpp:229`](../../../src/logic/animals/gait_dataset.cpp#L229) | **RW** | demonstrations walk a Free walker |

