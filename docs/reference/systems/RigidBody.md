---
title: "RigidBody"
kind: system
generated: tools/gen_reference.py
class: "RigidBodySys"
scope: "Both"
---
# RigidBody
Creates the Jolt bodies of new RigidBody, Ground and HeightField components and removes them when the components or entities go away.
| | |
|---|---|
| Kind | system |
| Class | `RigidBodySys` |
| Scope | Both |
| Needs renderer | no |
| Sources | [`src/physics/physics_sys.h:66`](../../../src/physics/physics_sys.h#L66), [`src/physics/physics_sys.cpp:84`](../../../src/physics/physics_sys.cpp#L84), [`src/physics/physics_sys.cpp:99`](../../../src/physics/physics_sys.cpp#L99), [`src/physics/physics_sys.cpp:168`](../../../src/physics/physics_sys.cpp#L168), [`src/physics/physics_sys.cpp:251`](../../../src/physics/physics_sys.cpp#L251), [`src/physics/physics_sys.cpp:263`](../../../src/physics/physics_sys.cpp#L263), [`src/physics/height_field.cpp:1`](../../../src/physics/height_field.cpp#L1) |

## Functionality

The bridge from ECS components to Jolt bodies, for the host registry (base, `dynamical`) and for every world registry. It works on the registry's `PhysicsWorld` context variable (`physicsWorld(reg)`, `src/physics/physics_world.h:139`: created with the default config, a Jolt thread pool, when the host has none; worlds get theirs from the template's `physics` block in `World::World`).

**Static geometry** (`createGrounds`, `src/physics/physics_sys.cpp:99`), run in `init` (so world systems can place bodies on it in their own init) and again at the start of every tick for components added later:
- every `Ground` not created yet becomes a static Jolt `BoxShape` of `size / 2` half extents whose top face is at `top_y` (centred on X/Z origin), on `PhysicsLayers::static_layer`, with the ground's friction and restitution;
- every `HeightField` not created yet: when its `wave_list` is empty the waves are drawn (`drawWaves`, `src/physics/height_field.cpp`) from its `seed`, or, when the seed is 0, from one draw of the world's `WorldRng::engine`; the heights are sampled (`sampleHeights`) and a static Jolt `HeightFieldShape` centred on the origin is added.
The body id is stored in the component's `body` field; when anything was added the broad phase is optimised once.

**Bodies** (tick): for each `Transform` + `RigidBody` whose `body` is still invalid it builds the shape (sphere of radius `half_extent.x`; capsule of half height `half_extent.y` and radius `half_extent.x`; box of `half_extent` with a convex radius at most half the smallest extent), wrapped in a `RotatedTranslatedShape` when `offset` is non zero. Motion type and layer: Static -> static layer, Dynamic/Kinematic -> `moving_layer`. Settings: friction, restitution, angular damping, `allow_sleeping` from the world config, user data = entity + 1 (so queries can find the entity, `bodyEntity`). Dynamic bodies additionally get: rotation locked (translation DOFs only) when `lock_rotation`, mass overridden (inertia recomputed) when `mass > 0`, `initial_velocity` and `initial_angular_velocity`, `LinearCast` motion quality (no tunnelling through thin terrain triangles) and enhanced internal edge removal. Non-static bodies are activated. Dynamic bodies also get a `PhysicsPose` seeded with the transform (both previous and current), which `Physics`/`PhysicsStep` then advance. A shape or body that fails (invalid shape, out of bodies) logs a warning and its `RigidBody` component is removed so it is not retried every frame.

**Removal**: in preinit it connects to `on_destroy<RigidBody>`, `on_destroy<Ground>` and `on_destroy<HeightField>`: removing the component or destroying its entity removes and destroys the Jolt body and resets `body`. In finish it disconnects and destroys every remaining height field, ground and rigid body (the destructor only disconnects).

## Lifecycle

### `preinit`

Gets or creates the registry's `PhysicsWorld`, makes sure `PhysicsStats` exists, connects the on_destroy handlers of `RigidBody`, `Ground` and `HeightField`.

### `init`

Creates the static bodies of every `Ground` and `HeightField` present (template entities exist by then).

### `tick`

Creates grounds/height fields added since, then a Jolt body for every `Transform` + `RigidBody` without one (plus its `PhysicsPose` when dynamic); removes `RigidBody` from entities whose body could not be made.

### `finish`

Disconnects the handlers and removes/destroys every body it made (height fields, grounds, rigid bodies).

## Expected behaviour

- After a tick every `Transform` + `RigidBody` entity has `created()` true, or has lost its `RigidBody` (with a warning) when Jolt refused it.
- Every dynamic body has a `PhysicsPose`; static and kinematic ones do not get one from this system.
- Destroying an entity or removing its `RigidBody`/`Ground`/`HeightField` removes its Jolt body immediately.
- Changing fields of an already created `RigidBody` (shape, mass, friction...) has no effect: the body is only built once.
- A `HeightField` with `seed` 0 in a world draws its waves from the world RNG, so it varies per world seed; a fixed seed gives the same hills in every world.
- Bodies are created in view iteration order; worlds stay deterministic for a given template and seed (tests S2.2, S2.3).

## Ordering

Must run before the step that simulates the bodies: in host scenes it comes after the gameplay systems that add bodies (`BoxThrower`, `PlayerSpawn`, ...) and before `TerrainColliders` and `Physics`; in world templates (`fixed` lane) it is first or near the start, before `WorldTerrain` and `PhysicsStep`. Host scenes: `base`, `forest`, `forest_herds`, `vegetation_test`, `vr_roller`, `player_fps`, `player_vr`, `player_horse`, `player_deer`. World templates: `common/box_world.json`, `common/sphere_world.json`, `common/sphere_world_hills.json`, `common/ik_world.json`, `common/ik_demo_world.json`, `common/rig_world.json`, `common/humanbot_world.json`, `common/humanbot_terrain_world.json`, `common/animal_world.json`, `common/animal_demo_world.json`, `common/animal_orders_world.json`, `common/animal_terrain_world.json`, `common/animal_demo_terrain_world.json`, `common/sandbox_world.json`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Transform`](../components/Transform.md) | **R** (read) | view | initial position and rotation of a new body (rotation normalised) |
| [`RigidBody`](../components/RigidBody.md) | **RW** (readwrite) | view, get, remove, on_destroy | reads the shape/motion/material fields, writes `body`; removed when the body cannot be made; on_destroy removes the Jolt body |
| [`PhysicsPose`](../components/PhysicsPose.md) | **W** (write) | emplace_or_replace | seeded with the transform for new dynamic bodies |
| [`Ground`](../components/Ground.md) | **RW** (readwrite) | view, get, on_destroy | static box bodies; `body` written |
| [`HeightField`](../components/HeightField.md) | **RW** (readwrite) | view, get, on_destroy | static height field bodies; `wave_list` drawn when empty, `body` written |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **RW** (readwrite) | find, emplace | the Jolt system bodies are added to (`physicsWorld(reg)` creates the default one when missing); `config().allow_sleeping` |
| [`PhysicsStats`](../components/PhysicsStats.md) | **W** (write) | find, emplace | created if missing (written by Physics and TerrainColliders) |
| [`WorldRng`](../components/WorldRng.md) | **RW** (readwrite) | find | one draw of `engine` for a `HeightField` with seed 0 (worlds only) |

## Side effects

- Adds and removes Jolt bodies (box, sphere, capsule, height field)
- Rebuilds the Jolt broad phase when static geometry was added
- Logs warnings when shapes are invalid or Jolt runs out of bodies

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
| `base` | host.pre |
| `devita_train` | world |
| `devita_view` | world |
| `forest` | host.pre |
| `forest_herds` | host.pre |
| `ik_check` | world |
| `ik_check_terrain` | world |
| `ik_walk_slope` | world |
| `ik_walk_terrain` | world |
| `player_deer` | host.pre, world |
| `player_fps` | host.pre |
| `player_horse` | host.pre |
| `player_vr` | host.pre |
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
| `vegetation_test` | host.pre |
| `vr_roller` | host.pre, world |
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
- T2.1-T2.2 tests/unit/jolt_runtime.cpp
- tests/unit/world.cpp
- PLAYER.* tests/unit/player.cpp
- tests/golden/base_probe.csv

## See also

- [docs/physical-agents/physics.md](../../../docs/physical-agents/physics.md)
- [docs/physical-agents/simulation.md](../../../docs/physical-agents/simulation.md)
- [CLAUDE.md (Physics)](../../../CLAUDE.md (Physics))

