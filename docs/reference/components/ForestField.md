---
title: "ForestField"
kind: context
generated: tools/gen_reference.py
header: "src/logic/vegetation/forest.h:35"
registered_as: ""
---
# ForestField

Where the forests are: cover 0..1 and kind of forest (stand) over the world, from patch noise and the land's slope.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/vegetation/forest.h:35`](../../../src/logic/vegetation/forest.h#L35) |

## Description

Held as `std::shared_ptr<ForestField>`. Defined on 8 m lattice nodes anchored to the world, bilinear between them; thread safe. `nodes(start, count, cover, stand)`, `cover(x, z)`, `stand(x, z)`, `landSlope(x, z)`; `params` (ForestParams: seed 1, patch_size 320, coverage 0.5, edge 0.1, max_slope 24, slope_fade 9, slope_reach 48, stand_size 130).

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `node` | `static constexpr float` | 8 | metres between lattice nodes |
| `params` | `const ForestParams` |  | parameters of the definition (with the system's overrides) |

## Lifecycle

Set by `Forest` init.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [CameraWalk](../systems/CameraWalk.md), [Herds](../systems/Herds.md) |
| **W** write | [Forest](../systems/Forest.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [CameraWalk](../systems/CameraWalk.md) | system | Host | **R** | find | `std::shared_ptr<ForestField>`: cover and stand lattice for planning; whether to wait for planting. |
| [Forest](../systems/Forest.md) | system | Host | **W** | insert_or_assign | `std::shared_ptr<ForestField>` |
| [Herds](../systems/Herds.md) | system | Host | **R** | find | `std::shared_ptr<ForestField>`: forest cover for `where` |

## Side effects of those systems

### [CameraWalk](../systems/CameraWalk.md)

- Reads vegetation species definitions and geometry from disk (once per species, on the main thread, during routing).
- Logs the chosen line, soil/herd scores and herds watched.
- Profiler: `profile::message` at start and end, `DY_FRAME_NAMED("Walk")` frames, a `Route the walk` zone.
- Ends the process (through `Input::EXIT`) with `exit`.

### [Forest](../systems/Forest.md)

- Creates plant entities (Transform + Plant) and destroys them with their chunk
- Reads `./resources/<definition>` and the vegetation library index (`resources/vegetation/library.json`)
- Logs a summary, warnings for unknown species, errors for a missing generator or a bad definition
- FastNoise2 sampling (field nodes) on the main thread

### [Herds](../systems/Herds.md)

- Creates and destroys animal entities as herds stream in and out around the viewer; destroys them all in finish
- Reads `resources/<definition>` (JSON) at init
- Deterministic per-cell PCG random draws seeded by `seed` and the cell
- Logs the definition summary (info), each spawned herd (debug), warnings for unusable members, errors for a bad definition

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/view/camera_walk.cpp:126`](../../../src/view/camera_walk.cpp#L126) | **R** | routes through open land and forest |
| [`src/logic/animals/herd.cpp:191`](../../../src/logic/animals/herd.cpp#L191) | **R** | herds |

