---
title: "PhysicsStats"
kind: context
generated: tools/gen_reference.py
header: "src/logic/components/rigid_body.h:80"
registered_as: ""
---
# PhysicsStats

Counters and timings of the host physics for the debug menu.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/components/rigid_body.h:80`](../../../src/logic/components/rigid_body.h#L80) |

## Description

Created on demand by `RigidBody`, `TerrainColliders` and `Physics` (`physicsStats(reg)`). Timings are wall clock and reported as 0 in deterministic runs.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `bodies` | `uint32_t` | 0 | Jolt bodies (Physics) |
| `active_bodies` | `uint32_t` | 0 | active rigid bodies (Physics) |
| `terrain_cells` | `uint32_t` | 0 | active terrain collider cells (TerrainColliders) |
| `terrain_triangles` | `uint32_t` | 0 | triangles of those cells |
| `steps_last_frame` | `int` | 0 | fixed steps taken this frame |
| `step_ms` | `float` | 0 | wall time of the steps |
| `colliders_ms` | `float` | 0 | wall time of the collider update |

## Lifecycle

Emplaced by the first host physics system; lives with the registry.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [DebugMenu](../systems/DebugMenu.md) |
| **W** write | [Physics](../systems/Physics.md), [RigidBody](../systems/RigidBody.md), [TerrainColliders](../systems/TerrainColliders.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [DebugMenu](../systems/DebugMenu.md) | system | Host | **R** | find | Physics statistics. |
| [Physics](../systems/Physics.md) | system | Host | **W** | find, emplace | `steps_last_frame`, `step_ms`, `bodies`, `active_bodies` |
| [RigidBody](../systems/RigidBody.md) | system | Both | **W** | find, emplace | created if missing (written by Physics and TerrainColliders) |
| [TerrainColliders](../systems/TerrainColliders.md) | system | Host | **W** | find, emplace | `colliders_ms`, `terrain_cells`, `terrain_triangles` |

## Side effects of those systems

### [DebugMenu](../systems/DebugMenu.md)

- ImGui window `Dynamical`.
- Creates torch entities and dynamic boxes with Jolt bodies on demand; destroys torch entities on demand.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

### [Physics](../systems/Physics.md)

- Steps the Jolt physics system (on its job system thread pool)
- Destroys fallen entities
- Tracy plots `Physics steps`, `Active bodies`; zones `Physics step`, `Jolt update`, `Fixed steps before/after`

### [RigidBody](../systems/RigidBody.md)

- Adds and removes Jolt bodies (box, sphere, capsule, height field)
- Rebuilds the Jolt broad phase when static geometry was added
- Logs warnings when shapes are invalid or Jolt runs out of bodies

### [TerrainColliders](../systems/TerrainColliders.md)

- Adds and removes static Jolt `MeshShape` bodies
- Runs taskflow jobs (required cells waited for, prefetched cells in the background)
- Reads `./resources/mclookup.bin` (MarchingCubes table) at construction
- Logs a warning when a mesh shape fails
- Tracy zone `Build collider cell`

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/view/systems/debug_menu.cpp:145`](../../../src/view/systems/debug_menu.cpp#L145) | **R** | shown in the debug menu |

