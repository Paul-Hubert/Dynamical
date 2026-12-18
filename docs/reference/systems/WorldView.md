---
title: "WorldView"
kind: system
generated: tools/gen_reference.py
class: "WorldViewSys"
scope: "Host"
---
# WorldView

Mirrors the bodies and shapes of the scene's worlds into host entities (`Transform` + `ModelRenderable` + `WorldViewLink`) laid out on a grid, interpolated between ticks, so the renderer only reads the host registry.

| | |
|---|---|
| Kind | system |
| Class | `WorldViewSys` |
| Scope | Host |
| Needs renderer | yes |
| Sources | [`src/view/world_view.h:16`](../../../src/view/world_view.h#L16), [`src/view/world_view.h:27`](../../../src/view/world_view.h#L27), [`src/view/world_view.cpp:33`](../../../src/view/world_view.cpp#L33), [`src/view/world_view.cpp:43`](../../../src/view/world_view.cpp#L43), [`src/view/world_view.cpp:50`](../../../src/view/world_view.cpp#L50), [`src/view/world_view.cpp:189`](../../../src/view/world_view.cpp#L189) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `worlds` | "all" or [int] | all | Worlds to draw; any non-array value means all. |
| `spacing` | float | 6.0 | Grid spacing between worlds (m). |
| `colors` | [[r, g, b(, a)], ...] | none | World i's bodies take `colors[i % n]` instead of their own. |

## Functionality

The renderer only reads the host registry; worlds have their own registries. Each `tick` (`world_view.cpp:50`), with `Worlds` and `ModelManager`, for every world (or only the indices in `worlds`), offset by `gridOffset(index, count, spacing)` (`world_view.cpp:43`: a row-major grid of ceil(sqrt(n)) columns centred on the origin, on XZ):

- each created `Ground` of the world becomes a grey slab (box primitive scaled to `Ground::size`, top at `top_y`, centred on x = z = 0 and always level: the tilt `applySlope` gives the ground's Jolt body is not drawn; its colour ignores `ModelRef` and `colors`);
- each created `RigidBody` with a `Transform` becomes a box (scale `2 * half_extent`), a sphere (`2 * half_extent.x`) or a generated capsule mesh (`ModelManager::add("capsule:<radius>:<half height>", capsuleMesh(...))`); its pose is the `PhysicsPose` interpolated with `WorldStepperState::alpha` when present, plus the rotated `RigidBody::offset`;
- each `WorldShape` with a `Transform` (drawn-only shapes, e.g. the walker's) the same way, without an offset;
- the colour is `ModelRef::color` when the source has one, else a hash of its entity id; with `colors`, world i takes `colors[i % n]`.

A host entity is created the first time a (world, source entity) key is seen, with `Transform`, `ModelRenderable` (model and colour fixed at creation) and `WorldViewLink`; afterwards only its `Transform` is updated. Keys not seen this frame (the body went away) have their host entity destroyed. `finish` destroys every host entity.

## Lifecycle

### `tick`

Creates/updates/destroys one host entity per world body or shape.

### `finish`

Destroys all host entities.

## Expected behaviour

- One host entity per visible world body/shape/ground, removed the frame its source disappears.
- Host `Transform` = world pose (interpolated by `alpha`) + grid offset.
- Model and colour of a host entity do not change after creation.

## Ordering

In `host.post` (after `WorldStepper` and the systems that move world bodies), before the renderer. Scenes: `test_boxes_view` (spacing 28), `sphere_view`, `sphere_view_heuristic`, `wheel_view`, `vr_roller` (spacing 0, two colours), `walker_view`, `walker_terrain_view`, `walker_demo_terrain_view`, `rig_anim`, `devita_view`, `ik_walk_slope`, `ik_walk_terrain`, `animal_view`, `animal_terrain_view`, `animal_demo_view`, `sandbox_view`, `player_deer`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Ground`](../components/Ground.md) | **R** (read) | view | World: `created()`, `top_y`, `size`. |
| [`RigidBody`](../components/RigidBody.md) | **R** (read) | view | World: `created()`, `shape`, `half_extent`, `offset`. |
| [`Transform`](../components/Transform.md) | **RW** (readwrite) | view, emplace, get, create_entity, destroy_entity | World: source poses (read). Host: created and written. |
| [`PhysicsPose`](../components/PhysicsPose.md) | **R** (read) | try_get | World: previous/current pose for interpolation. |
| [`ModelRef`](../components/ModelRef.md) | **R** (read) | try_get | World: `color`. |
| [`WorldShape`](../components/WorldShape.md) | **R** (read) | view | World: `type`, `half_extent`. |
| [`ModelRenderable`](../components/ModelRenderable.md) | **W** (write) | emplace, destroy_entity | Host entities. |
| [`WorldViewLink`](../components/WorldViewLink.md) | **W** (write) | emplace, destroy_entity, create_entity | Host entities: source world and entity. |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Worlds`](../components/Worlds.md) | **R** (read) | find | All world registries. |
| [`ModelManager`](../components/ModelManager.md) | **RW** (readwrite) | find | `load` primitives, `add` generated capsule meshes (new model entities, GPU uploads). |
| [`WorldStepperState`](../components/WorldStepperState.md) | **R** (read) | find | `alpha`. |

## Side effects

- Creates and destroys host entities.
- Generates capsule meshes and uploads them (ModelManager).

## Scenes

| Scene | Lane |
|---|---|
| `animal_demo_view` | host.post |
| `animal_terrain_view` | host.post |
| `animal_view` | host.post |
| `devita_view` | host.post |
| `ik_walk_slope` | host.post |
| `ik_walk_terrain` | host.post |
| `player_deer` | host.post |
| `rig_anim` | host.post |
| `sandbox_view` | host.post |
| `sphere_view` | host.post |
| `sphere_view_heuristic` | host.post |
| `test_boxes_view` | host.post |
| `vr_roller` | host.post |
| `walker_demo_terrain_view` | host.post |
| `walker_terrain_view` | host.post |
| `walker_view` | host.post |
| `wheel_view` | host.post |

## Tests

- `tests/capture/worlds_boxes.capture.json`, `worlds_stepper.capture.json`

## See also

- [docs/physical-agents/scenes.md](../../physical-agents/scenes.md)

