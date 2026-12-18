---
title: "PhysicsStep"
kind: system
generated: tools/gen_reference.py
class: "PhysicsStepSys"
scope: "World"
---
# PhysicsStep

One fixed tick of a world's Jolt simulation: kinematic bodies follow their Transforms, PhysicsConfig::substeps Jolt updates, then dynamic bodies' poses written back.

| | |
|---|---|
| Kind | system |
| Class | `PhysicsStepSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/physics/physics_sys.h:137`](../../../src/physics/physics_sys.h#L137), [`src/physics/physics_sys.cpp:533`](../../../src/physics/physics_sys.cpp#L533), [`src/physics/physics_sys.cpp:537`](../../../src/physics/physics_sys.cpp#L537) |

## Functionality

The step of a world registry (training, tests, viewer worlds). It runs in the world's fixed lane with `h` = `WorldClock::dt` (1 / `physics_hz` of the template's `clock`).

1. Every created *kinematic* `RigidBody` is moved to its `Transform` (`MoveKinematic` over `h`; no zero-scale exception, unlike `Physics`).
2. `PhysicsConfig::substeps` (template `physics.substeps`, at least 1) Jolt updates of `h / substeps` each.
3. For every `Transform` + `RigidBody` + `PhysicsPose` with a body, the previous pose is kept in `prev_*`, the new pose read from Jolt and written **directly** to the `Transform` (no interpolation: worlds are not drawn between ticks; `WorldView` interpolates with the `PhysicsPose` itself).

There is no accumulator, no kill height and no `FixedSteps` hooks here: what acts on bodies at the physics rate in a world is simply an earlier system of the fixed lane.

## Lifecycle

### `preinit`

Gets the world's `PhysicsWorld` (created from the template by `World`; `physicsWorld(reg)` emplaces a default one when missing).

### `tick`

Kinematic follow, `substeps` Jolt updates, poses copied into `PhysicsPose` and `Transform`.

## Expected behaviour

- After the tick, each dynamic body's `Transform` equals its Jolt pose and `PhysicsPose::position/rotation`; `prev_*` hold the pose of the tick before.
- A world's simulation is deterministic for a given template and seed with `threads: 1` (S2.2, S2.3).
- Kinematic bodies arrive at their Transform at the end of the tick.

## Ordering

World fixed lane, after the systems that create bodies (`RigidBody`), build ground (`WorldTerrain`) and apply actions/forces (`TrainerActions@act`, controllers, drives), and before the systems that read the result (tasks, rewards, `*@observe`). Templates: `common/box_world.json`, `common/sphere_world.json`, `common/sphere_world_hills.json`, `common/ik_world.json`, `common/ik_demo_world.json`, `common/rig_world.json`, `common/humanbot_world.json`, `common/humanbot_terrain_world.json`, `common/animal_world.json`, `common/animal_demo_world.json`, `common/animal_orders_world.json`, `common/animal_terrain_world.json`, `common/animal_demo_terrain_world.json`, `common/sandbox_world.json`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Transform`](../components/Transform.md) | **RW** (readwrite) | view | read for kinematic bodies; written for dynamic bodies with a `PhysicsPose` |
| [`RigidBody`](../components/RigidBody.md) | **R** (read) | view | `motion`, `body` |
| [`PhysicsPose`](../components/PhysicsPose.md) | **RW** (readwrite) | view | shifted to `prev_*`, refreshed from Jolt |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **RW** (readwrite) | find, emplace | `config().substeps`, `step()`, `MoveKinematic`, pose reads (`physicsWorld(reg)` creates a default one if the template made none) |

## Side effects

- Steps the world's Jolt system (JobSystemSingleThreaded with `threads: 1`)
- Tracy zone `Jolt update`

## Scenes

| Scene | Lane |
|---|---|
| `animal_demo` | world |
| `animal_demo_terrain` | world |
| `animal_demo_view` | world |
| `animal_eval` | world |
| `animal_orders_eval` | world |
| `animal_orders_train` | world |
| `animal_stand` | world |
| `animal_terrain_eval` | world |
| `animal_terrain_train` | world |
| `animal_terrain_view` | world |
| `animal_train` | world |
| `animal_view` | world |
| `devita_train` | world |
| `devita_view` | world |
| `ik_check` | world |
| `ik_check_terrain` | world |
| `ik_walk_slope` | world |
| `ik_walk_terrain` | world |
| `player_deer` | world |
| `rig_anim` | world |
| `rig_check` | world |
| `sandbox_eval` | world |
| `sandbox_heuristic` | world |
| `sandbox_puppet` | world |
| `sandbox_train` | world |
| `sandbox_view` | world |
| `sphere_roll` | world |
| `sphere_roll_hills` | world |
| `sphere_view` | world |
| `sphere_view_heuristic` | world |
| `test_boxes` | world |
| `test_boxes_view` | world |
| `vr_roller` | world |
| `walker_demo` | world |
| `walker_demo_gait` | world |
| `walker_demo_terrain` | world |
| `walker_demo_terrain_view` | world |
| `walker_eval` | world |
| `walker_terrain_eval` | world |
| `walker_terrain_train` | world |
| `walker_terrain_view` | world |
| `walker_train` | world |
| `walker_view` | world |
| `wheel_roll` | world |
| `wheel_view` | world |

## Tests

- S2.1-S2.3 tests/unit/test_boxes.cpp
- S2.4 tests/unit/friction_combine.cpp
- tests/unit/world.cpp
- SR.* tests/unit/sphere_roller.cpp
- tests/capture/worlds_boxes.capture.json

## See also

- [docs/physical-agents/simulation.md](../../physical-agents/simulation.md)
- [docs/physical-agents/physics.md](../../physical-agents/physics.md)

