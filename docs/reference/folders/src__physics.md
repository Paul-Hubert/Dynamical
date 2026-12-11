---
title: "src/physics"
kind: folder
generated: tools/gen_reference.py
---
# `src/physics/`

Jolt Physics integration: the process-wide runtime, the per-registry PhysicsWorld, the RigidBody / TerrainColliders / Physics / PhysicsStep / WorldTerrain systems, marching cubes terrain colliders and height fields.

## How it fits together

`JoltRuntime` (one per process, in each main) owns Jolt's global state. `PhysicsWorld` is a registry context variable wrapping a `JPH::PhysicsSystem` with its job system and temp allocator, the object layers (static, moving, agent, sensor, animal) and their collision table, friction/restitution combine rules, and static-geometry queries (`groundBelow`, `castStatic`, `sphereContact`). The host gets the default config (thread pool); each world gets the template's `physics` block (usually `threads: 1`).

Systems (`physics_sys.*`):
- `RigidBody` (host and worlds): Jolt bodies from `RigidBody`, `Ground`, `HeightField` components; removed on component/entity destruction.
- `TerrainColliders` (host) and `WorldTerrain` (worlds): `TerrainColliders` builds static mesh colliders of the marching cubes terrain in 64 m cells around moving bodies (and `TerrainNeeds` / `TerrainUsers` boxes), from loaded chunks or the `TerrainGenerator`, prefetched on taskflow in the host, evicted after 5 s idle.
- `Physics` (host): fixed 60 Hz accumulator (`FixedStepClock`), kinematic follow, `FixedSteps` hooks around each Jolt step, Transform interpolation between steps (`PhysicsPose`), kill height.
- `PhysicsStep` (worlds): one fixed tick with `substeps` Jolt updates, poses written back.

Typical host order: gameplay -> `RigidBody` -> `TerrainColliders` -> `Physics` -> view; world fixed lane: `RigidBody`, `WorldTerrain`, actions, `PhysicsStep`, observations.

## Files

| File | Role |
|---|---|
| [`height_field.cpp`](../../../src/physics/height_field.cpp) | `drawWaves`, `sampleHeights`, `HeightField::height`: the plane-wave hills of a `HeightField` |
| [`height_field.h`](../../../src/physics/height_field.h) | height field helpers |
| [`jolt_runtime.cpp`](../../../src/physics/jolt_runtime.cpp) | Jolt allocator, trace/assert hooks, factory and type registration, live allocation counter |
| [`jolt_runtime.h`](../../../src/physics/jolt_runtime.h) | `JoltRuntime` |
| [`physics_sys.cpp`](../../../src/physics/physics_sys.cpp) | `RigidBodySys`, `TerrainCollidersSys`, `WorldTerrainSys`, `PhysicsSys`, `PhysicsStepSys`, `FixedSteps`, `FixedStepClock` |
| [`physics_sys.h`](../../../src/physics/physics_sys.h) | physics systems and the `PhysicsPose`, `FixedStepClock`, `FixedSteps`, `TerrainNeeds` types |
| [`physics_world.cpp`](../../../src/physics/physics_world.cpp) | `PhysicsWorld`: Jolt system setup, combine rules, ray/shape queries, step |
| [`physics_world.h`](../../../src/physics/physics_world.h) | `PhysicsLayers`, layer filters, `PhysicsConfig`, `PhysicsWorld`, `physicsWorld(reg)`, glm/Jolt conversions |
| [`terrain_colliders.cpp`](../../../src/physics/terrain_colliders.cpp) | `TerrainColliders`: cells, jobs, activation, prefetch, eviction |
| [`terrain_colliders.h`](../../../src/physics/terrain_colliders.h) | `Bounds`, `TerrainUsers`, `TerrainColliders` |

## Systems implemented here

- [Physics](../systems/Physics.md): Steps the host's Jolt world at a fixed 60 Hz, runs the FixedSteps hooks around each step, and interpolates the Transforms of dynamic bodies between the last two steps.
- [PhysicsStep](../systems/PhysicsStep.md): One fixed tick of a world's Jolt simulation: kinematic bodies follow their Transforms, PhysicsConfig::substeps Jolt updates, then dynamic bodies' poses written back.
- [RigidBody](../systems/RigidBody.md): Creates the Jolt bodies of new RigidBody, Ground and HeightField components and removes them when the components or entities go away.
- [TerrainColliders](../systems/TerrainColliders.md): Builds static Jolt mesh colliders of the marching cubes terrain, on the CPU, only in the cells the host's moving bodies will reach this frame, and prefetches those on their path.
- [WorldTerrain](../systems/WorldTerrain.md): Marching cubes ground of a world: TerrainColliders on the world's PhysicsWorld, built synchronously each tick around every dynamic body and ragdoll.

## Components and context types defined here

- [`FixedStepClock`](../components/FixedStepClock.md) (context): The host's fixed 60 Hz step accumulator, shared by TerrainColliders (look-ahead) and Physics (steps).
- [`FixedSteps`](../components/FixedSteps.md) (context): Hooks the host's systems run at the physics rate, before and after each Jolt step of Physics.
- [`PhysicsPose`](../components/PhysicsPose.md) (component): Last two simulated poses of a dynamic body.
- [`PhysicsWorld`](../components/PhysicsWorld.md) (context): A Jolt physics system with its job system and temporary allocator.
- [`TerrainColliders`](../components/TerrainColliders.md) (context): Static Jolt mesh colliders of the marching cubes terrain, built on the CPU in 64 m cells where bodies are or are heading.
- [`TerrainNeeds`](../components/TerrainNeeds.md) (context): Boxes of the world that need terrain colliders this frame without a dynamic RigidBody in them.
- [`TerrainUsers`](../components/TerrainUsers.md) (context): Jolt bodies that are not RigidBody components (a ragdoll's segments) but need the terrain under them; read by WorldTerrain.

