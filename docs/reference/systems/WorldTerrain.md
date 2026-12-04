# WorldTerrain

`WorldTerrainSys` · [`src/physics/physics_sys.cpp`](../../../src/physics/physics_sys.cpp) · scope World · renderer no · folder [src/physics](../folders/src/physics/README.md)

The marching cubes ground of a simulation world (sphere rolling, terrain walkers, animals on terrain). It owns a [TerrainColliders](../components/TerrainColliders.md) on the world's own [PhysicsWorld](../components/PhysicsWorld.md) and, on every fixed tick, builds the collider cells around each dynamic body and around the world's ragdoll, inline, before the step. Unlike the host's [TerrainColliders](TerrainColliders.md) system it never prefetches and never uses threads: worlds already run in parallel.

## Behaviour

**Constructor**: reads `seed`, `margin`, `below`.

**preinit**

1. Emplaces `std::shared_ptr<TerrainGenerator>` with `TerrainGenerator(seed)` (EnTT's `emplace` keeps an existing one).
2. Creates a `TerrainColliders` on the world's `PhysicsWorld` (it takes the generator just emplaced and reads `resources/mclookup.bin`) and emplaces it as `std::shared_ptr<TerrainColliders>`. Agent systems use it to spawn on the ground (`require()`, `surfaceHeight()`) and decide on it whether to post [TerrainUsers](../components/TerrainUsers.md).

**tick** (fixed lane, `h` = the world's physics step)

1. For every created, dynamic [RigidBody](../components/RigidBody.md): the Jolt bounds swept by `velocity x h`, grown by `margin`, and extended `below` metres downward (so the ground under a falling body is there).
2. When [TerrainUsers](../components/TerrainUsers.md) lists bodies (a ragdoll's segments): one box around all their swept and grown bounds, extended `below` downward.
3. `TerrainColliders::update(required, {}, tick x dt)` with the [WorldClock](../components/WorldClock.md) time: the cells are sorted, built inline in order (no `tf::Executor` in a world), added as static mesh bodies, and cells idle for 5 s of world time are evicted. A world has no [ChunkMap](../components/ChunkMap.md), so densities always come from the generator.

**finish**: removes every cell body (`clear()`).

## Parameters

| Param | Default | Meaning |
|---|---|---|
| `seed` | 1337 | terrain generator seed (the host's terrain is 1337 too) |
| `margin` | 2.0 | metres added around each body's swept bounds |
| `below` | 6.0 | metres the bounds reach further down |

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [RigidBody](../components/RigidBody.md) | read | fixed | dynamic bodies that need ground |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [TerrainGenerator](../components/TerrainGenerator.md) | create | preinit | `std::shared_ptr<TerrainGenerator>(seed)` |
| [TerrainColliders](../components/TerrainColliders.md) | create | preinit | `std::shared_ptr<TerrainColliders>`, shared with the agents |
| [PhysicsWorld](../components/PhysicsWorld.md) | create, readwrite | preinit, fixed | the world's bodies |
| [WorldClock](../components/WorldClock.md) | read | fixed | time for eviction (required) |
| [TerrainUsers](../components/TerrainUsers.md) | read | fixed | ragdoll bodies (optional) |
| [ChunkMap](../components/ChunkMap.md) | read | fixed | looked up by `TerrainColliders`; worlds have none |
| [tf::Executor](../components/tf_Executor.md) | read | fixed | looked up by `TerrainColliders`; worlds have none, so the build is inline |

## Side effects

- Adds and removes static Jolt `MeshShape` bodies in the world's physics system; meshes cells on the calling thread.
- Reads `resources/mclookup.bin` in preinit (throws when missing).

## Order and dependencies

- In a world's `fixed` lane after [RigidBody](RigidBody.md) (bodies created) and before the agent factories and controls that spawn on the ground, and before [PhysicsStep](PhysicsStep.md). In `sphere_world`: `RigidBody`, `WorldTerrain`, `TrainerActions@act`, `SphereControl`, `PhysicsStep`, ...
- Templates: `sphere_world` (scenes `sphere_roll`, `sphere_view`, `sphere_view_heuristic`, `vr_roller`, `wheel_roll`, `wheel_view`), `humanbot_terrain_world` (`walker_terrain_train`, `walker_terrain_eval`, `walker_terrain_view`), `animal_terrain_world` (`animal_terrain_train`, `animal_terrain_eval`, `animal_terrain_view`).

## Tests

- `SR.11 marching cubes ground` (`tests/unit/sphere_roller.cpp`): the sphere spawns on the ground, cells are active, the controller beats zero torque.
- `TW.*` (`tests/unit/terrain_walker.cpp`) run `walker_terrain_train` and `walker_terrain_eval`, whose worlds (`humanbot_terrain_world`) use it.
