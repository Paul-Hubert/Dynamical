# WorldTerrain

| | |
|---|---|
| Class | `dy::WorldTerrainSys` (`src/physics/physics_sys.h`, `src/physics/physics_sys.cpp`), the work done by `dy::TerrainColliders` (`src/physics/terrain_colliders.cpp`) |
| Registered | `src/scene/system_registry.cpp` — scope World, needs renderer no |
| Params | `seed` (int, 1337): seed of the world's `TerrainGenerator` (the host's terrain is 1337); `margin` (float, 2.0): metres added around each body's swept bounds; `below` (float, 6.0): metres more under them, so the ground under a falling body is there |
| Runs | world fixed lane, Every phase: after `RigidBody` (bodies created) and before `PhysicsStep` |

## Purpose

The marching cubes ground of a world (sphere roller, terrain walker, animal terrain worlds): the same density function
as the viewer's terrain, made collidable around the world's bodies on its own `PhysicsWorld`, with no chunks and no
renderer.

## Behaviour

**Constructor**: reads `seed`, `margin`, `below` from the params (`params.value`, defaults above).

**preinit**: emplaces `std::shared_ptr<TerrainGenerator>(seed)` in the world's context, then a `TerrainColliders` on the
world's `PhysicsWorld` (which picks up that generator), shared as the context variable
`std::shared_ptr<TerrainColliders>`. Other world systems use it in `init` to spawn on the ground (`require`,
`surfaceHeight`) and the ragdoll builders check for it before posting `TerrainUsers`.

**tick(h)**:

1. For every created dynamic `RigidBody`: its world bounds, grown by `velocity × h` and `margin`, with `below` more
   downward, are required.
2. When `TerrainUsers` has bodies (a ragdoll's segments): one box around all of them, each grown the same way, with
   `below` more downward.
3. `TerrainColliders::update(required, {}, tick × dt)`: the overlapping 64 m cells are built in sorted order and their
   static bodies added before the step. The world has no `tf::Executor` and no `ChunkMap`, so cells are meshed inline
   from `TerrainGenerator::sample` and never prefetched; cells unused for 5 s of world time are evicted.

**finish**: `TerrainColliders::clear()` removes every cell body.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `TerrainGenerator` | context | W | emplace `std::shared_ptr<TerrainGenerator>` |
| `TerrainColliders` | context | W | emplace `std::shared_ptr<TerrainColliders>` |
| `PhysicsWorld` | context | RW | body locks, cell bodies |
| `WorldClock` | context | R | get |
| `TerrainUsers` | context | R | find |
| `RigidBody` | component | R | view |
| `ChunkMap` | context | R | find (absent in worlds) |
| `Executor` | context | R | find (absent in worlds) |

## Side effects

- CPU marching cubes and Jolt `MeshShape` creation inline in the world's tick; static bodies created and destroyed.
- `resources/mclookup.bin` read at preinit (throws when missing).

## Interactions

- Spawning systems (`SphereTask`, the walker and animal factories) use the shared `TerrainColliders` in init.
- `HumanBot` / animal ragdoll builders post `TerrainUsers` when the world has a `TerrainColliders`.

## Tests and scenes

`SR.11` (`tests/unit/sphere_roller.cpp`, marching cubes ground), `SR.16` (`tests/onnx/policy_runner.cpp`), and the
terrain walker tests `TW.*` (`tests/unit/terrain_walker.cpp`).
