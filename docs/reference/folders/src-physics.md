# src/physics

Jolt 5.5 integration: the process-wide runtime, a `PhysicsWorld` per registry, the systems that create bodies from
components and step them (host at a fixed 60 Hz with interpolation, worlds one fixed tick at a time), the marching
cubes terrain colliders and the wave height field.

## Files

| File | What |
|---|---|
| `jolt_runtime.h`, `jolt_runtime.cpp` | `JoltRuntime`: Jolt's allocator (counting live allocations), trace and assert hooks, factory and type registration; one per main, outliving every `PhysicsWorld` |
| `physics_world.h`, `physics_world.cpp` | `PhysicsLayers` (static, moving, agent, sensor, animal and their collision table), broad phase layers and filters, `Combine`, `PhysicsConfig`, `PhysicsWorld` (Jolt system, job system, temp allocator; `step`, `groundBelow`, `castStatic`, `sphereContact`), `physicsWorld(reg)`, glm / Jolt conversions |
| `physics_sys.h`, `physics_sys.cpp` | `PhysicsPose`, `FixedStepClock`, `FixedSteps`, `TerrainNeeds`; the systems `RigidBodySys`, `TerrainCollidersSys`, `WorldTerrainSys`, `PhysicsSys`, `PhysicsStepSys` |
| `terrain_colliders.h`, `terrain_colliders.cpp` | `Bounds`, `TerrainUsers`, `TerrainColliders`: static mesh colliders in cells of 16³ cubes, built where bodies are (in sorted order) or prefetched where they head, from the chunk volumes or straight from `TerrainGenerator::sample`, evicted after 5 s idle |
| `height_field.h`, `height_field.cpp` | `drawWaves` (log-uniform wavelengths, equal steepest slopes), `sampleHeights` (row-major samples for `HeightFieldShapeSettings`), `HeightField::height` |

## Main types and entry points

- `PhysicsWorld` (context variable of every registry with physics). In a world it comes from the template's `physics`
  block; on the host the first physics system emplaces it with the default config (a thread pool of cores / 2 - 1).
- Layers: agents collide with static and moving bodies and sensors but not with each other; animals collide with
  each other (sandbox); static and sensor layers only query moving bodies.
- Component bodies: `RigidBody`, `Ground`, `HeightField` (`src/logic/components/rigid_body.h`), created by the
  `RigidBody` system; body user data = entity + 1.
- Host hooks: `FixedSteps` (before / after each Jolt step), `TerrainNeeds` (boxes that need terrain).

## Systems defined here

[RigidBody](../systems/RigidBody.md), [TerrainColliders](../systems/TerrainColliders.md),
[Physics](../systems/Physics.md), [PhysicsStep](../systems/PhysicsStep.md), [WorldTerrain](../systems/WorldTerrain.md)
(registered in `src/scene/system_registry.cpp`).

Tests: `T2.1`, `T2.2`, layer test (`tests/unit/jolt_runtime.cpp`), `S2.1` to `S2.4` (`tests/unit/test_boxes.cpp`,
`tests/unit/friction_combine.cpp`).
