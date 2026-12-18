---
title: "TerrainColliders"
kind: system
generated: tools/gen_reference.py
class: "TerrainCollidersSys"
scope: "Host"
---
# TerrainColliders

Builds static Jolt mesh colliders of the marching cubes terrain, on the CPU, only in the cells the host's moving bodies will reach this frame, and prefetches those on their path.

| | |
|---|---|
| Kind | system |
| Class | `TerrainCollidersSys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/physics/physics_sys.h:87`](../../../src/physics/physics_sys.h#L87), [`src/physics/physics_sys.cpp:306`](../../../src/physics/physics_sys.cpp#L306), [`src/physics/physics_sys.cpp:315`](../../../src/physics/physics_sys.cpp#L315), [`src/physics/terrain_colliders.h:42`](../../../src/physics/terrain_colliders.h#L42), [`src/physics/terrain_colliders.cpp:57`](../../../src/physics/terrain_colliders.cpp#L57), [`src/physics/terrain_colliders.cpp:88`](../../../src/physics/terrain_colliders.cpp#L88), [`src/physics/terrain_colliders.cpp:133`](../../../src/physics/terrain_colliders.cpp#L133), [`src/physics/terrain_colliders.cpp:158`](../../../src/physics/terrain_colliders.cpp#L158) |

## Functionality

The host (base) side of the terrain collision. It owns a `TerrainColliders` object (`src/physics/terrain_colliders.h:42`) on the host `PhysicsWorld`. The world is cut into fixed cells of 16^3 marching cubes (64 m, `cell_size`); four cells per chunk side.

Each tick, using the `FixedStepClock` (the same accumulator `Physics` uses):
1. The boxes posted in `TerrainNeeds` (the ground under a player's legs, which has no dynamic body in it) are taken and the list cleared.
2. `steps = clock.stepsFor(dt)`: when `Physics` will take no step this frame nothing is built (the needs are still consumed).
3. For every *created dynamic* `RigidBody` it reads the body's world bounds and velocity from Jolt (no locking) and adds the bounds swept by `velocity * steps * 1/60` plus a 1 m margin to the *required* list, and, except in deterministic runs, the bounds swept by `velocity * 1 s` (`lookahead`) plus 4 m to the *prefetch* list. The `TerrainNeeds` boxes are appended to the required list.
4. `TerrainColliders::update(required, prefetch, sim_time)` (`src/physics/terrain_colliders.cpp:158`):
   - required cells are sorted (x, y, z) and de-duplicated; new ones get a job whose samples are copied from the loaded chunk's `ChunkVolume` when the chunk is in `ChunkMap` (or marked empty when it has `ChunkEmpty`), else they are generated straight from the `TerrainGenerator` (`sample`), so collision works headless or before the chunk streamed in. New required jobs are run in parallel on the `tf::Executor` and waited for (inline without an executor); each meshes 17^3 samples with the CPU `MarchingCubes` (shared vertices, so Jolt can detect internal edges) into a `MeshShape`;
   - every required cell is then activated in sorted order (a prefetched job still running is waited for): a static body on `static_layer`, friction 0.8, at the cell origin, or the cell is marked empty;
   - prefetch cells not known yet get a background `silent_async` job; their bodies are only added once required;
   - cells not used for 5 s of simulation time (`eviction_delay`, compared with `FixedStepClock::sim_time`) are evicted and their bodies removed in one batch (a cell whose job is still building is kept until it is done).
5. It writes `PhysicsStats::colliders_ms` (0 in deterministic runs), `terrain_cells` (active cells) and `terrain_triangles`.

In finish it waits for every job and removes every collider body. The generator used is the `std::shared_ptr<TerrainGenerator>` context variable found at construction (preinit), else a private default one (seed 1337).

## Lifecycle

### `preinit`

Creates the `TerrainColliders` on the host `PhysicsWorld` (grabbing the context `TerrainGenerator` if `ChunkGenerator` already made it) and makes sure `PhysicsStats` exists.

### `tick`

Consumes `TerrainNeeds`; if Physics will step this frame, builds/activates the required cells around dynamic bodies, prefetches cells on their 1 s path, evicts idle cells, updates `PhysicsStats`.

### `finish`

`TerrainColliders::clear()`: waits for jobs, removes and destroys every collider body.

## Expected behaviour

- Before `Physics` steps, every cell overlapping a dynamic body's bounds swept over this frame's steps (+1 m), and every `TerrainNeeds` box, has its static collider in Jolt.
- Collider bodies are added in sorted cell order, and in deterministic runs there is no background prefetch, so simulations are reproducible.
- Colliders are identical whether the chunk was streamed (`ChunkVolume`) or not (`TerrainGenerator::sample`), because both sample the same grid.
- A cell no body came near for 5 s of simulation is removed.
- On frames where Physics takes no step, nothing is built and `TerrainNeeds` is still emptied.

## Ordering

Host pre tick, after `RigidBody` (bodies must be created to be seen) and after the systems that post `TerrainNeeds` (`PlayerLegs`), and immediately before `Physics`, which takes the steps it looked ahead at. Reuses densities when `ChunkGenerator` runs earlier. Scenes: `base`, `forest`, `forest_herds`, `vegetation_test`, `vr_roller`, `player_fps`, `player_vr`, `player_horse`. Worlds use `WorldTerrain` instead.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`RigidBody`](../components/RigidBody.md) | **R** (read) | view | created dynamic bodies whose Jolt bounds and velocity are read |
| [`ChunkVolume`](../components/ChunkVolume.md) | **R** (read) | try_get | densities of a loaded chunk, copied into a collider job |
| [`ChunkEmpty`](../components/ChunkEmpty.md) | **R** (read) | all_of | a cell of an empty chunk has no collider |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **RW** (readwrite) | find, emplace | bodies read through `GetBodyLockInterfaceNoLock`; static collider bodies added and removed |
| [`FixedStepClock`](../components/FixedStepClock.md) | **RW** (readwrite) | find, emplace | `stepsFor(dt)` and `sim_time`; created if missing |
| [`TerrainNeeds`](../components/TerrainNeeds.md) | **RW** (readwrite) | find | boxes taken and cleared |
| [`PhysicsStats`](../components/PhysicsStats.md) | **W** (write) | find, emplace | `colliders_ms`, `terrain_cells`, `terrain_triangles` |
| [`RunArgs`](../components/RunArgs.md) | **R** (read) | find | `deterministic()`: no prefetch, timings 0 |
| [`ChunkMap`](../components/ChunkMap.md) | **R** (read) | find | finds the chunk of a cell |
| [`TerrainGenerator`](../components/TerrainGenerator.md) | **R** (read) | find | `std::shared_ptr<TerrainGenerator>` used to sample cells of unloaded chunks |
| [`Executor`](../components/Executor.md) | **R** (read) | find | parallel build of required cells, background prefetch |

## Side effects

- Adds and removes static Jolt `MeshShape` bodies
- Runs taskflow jobs (required cells waited for, prefetched cells in the background)
- Reads `./resources/mclookup.bin` (MarchingCubes table) at construction
- Logs a warning when a mesh shape fails
- Tracy zone `Build collider cell`

## Scenes

| Scene | Lane |
|---|---|
| `base` | host.pre |
| `forest` | host.pre |
| `forest_herds` | host.pre |
| `player_fps` | host.pre |
| `player_horse` | host.pre |
| `player_vr` | host.pre |
| `vegetation_test` | host.pre |
| `vr_roller` | host.pre |

## Tests

- PLAYER.* tests/unit/player.cpp
- MOUNT.* tests/unit/mount.cpp
- tests/golden/base_probe.csv (base scene boxes on the terrain)
- tests/capture/player_fps.capture.json

## See also

- [CLAUDE.md (Physics, Terrain colliders)](../../../CLAUDE.md)
- [docs/physical-agents/physics.md](../../physical-agents/physics.md)
- [docs/players.md](../../players.md)

