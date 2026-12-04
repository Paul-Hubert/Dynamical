# TerrainColliders

`TerrainCollidersSys` · [`src/physics/physics_sys.cpp`](../../../src/physics/physics_sys.cpp) · scope Host · renderer no · folder [src/physics](../folders/src/physics/README.md)

Collision for the marching cubes terrain of the host: the world is cut into cells of 16³ marching cubes (64 m), and only the cells that the host's moving bodies will touch in this frame's physics steps are meshed on the CPU and added to Jolt as static mesh bodies, before [Physics](Physics.md) steps. Cells on the bodies' predicted path are built ahead in the background, and cells nobody came near for 5 s of simulation are removed. Collision works without the renderer or chunk streaming.

## Behaviour

**Constructor / preinit**: makes the `TerrainColliders` object on the registry's [PhysicsWorld](../components/PhysicsWorld.md). It loads the marching cubes table (`resources/mclookup.bin`, throws when missing) and takes the context's `std::shared_ptr<TerrainGenerator>` when [ChunkGenerator](ChunkGenerator.md) already made it, else creates its own (seed 1337, the same terrain). Ensures [PhysicsStats](../components/PhysicsStats.md) exists.

**tick**

1. Takes the boxes in [TerrainNeeds](../components/TerrainNeeds.md) (the ground under a player's legs) and clears the list.
2. Asks the [FixedStepClock](../components/FixedStepClock.md) how many 60 Hz steps the coming [Physics](Physics.md) tick will take for this `dt` (`stepsFor`, at most 4). With none, returns: nothing is built or evicted this frame.
3. For every created, dynamic [RigidBody](../components/RigidBody.md): reads its Jolt world bounds and linear velocity (no locking). **Required** bounds are the body's bounds swept by `velocity x steps / 60` and grown by 1 m. **Prefetch** bounds are swept by `velocity x 1 s` (`lookahead`) and grown by 4 m; none in fixed-clock runs (`RunArgs::deterministic`).
4. Adds the `TerrainNeeds` boxes to the required list and calls `TerrainColliders::update(required, prefetch, sim_time)`:
   - Required cells are collected, sorted by (x, y, z) and deduplicated, so bodies are always added in the same order (deterministic simulation). New cells get a job. When the context has a [ChunkMap](../components/ChunkMap.md) and the cell's chunk is loaded, the job copies the 17³ densities from the chunk's [ChunkVolume](../components/ChunkVolume.md) (or is empty at once for a [ChunkEmpty](../components/ChunkEmpty.md) chunk); otherwise the job samples them with `TerrainGenerator::sample` (identical values). New required jobs run in a `tf::Taskflow` `for_each` on the context's `tf::Executor` and are waited for, or inline in order without an executor.
   - Each job meshes its cell with the CPU marching cubes (shared vertices, so Jolt finds internal edges) and builds a `MeshShape`. Every required cell is then activated: a prefetched cell still building is waited for; a cell with triangles becomes a static body (friction 0.8, STATIC layer, not activated) at `cell x 64 m`.
   - Prefetch cells (only with an executor) get a job run with `silent_async`; their body is only added once they are required.
   - `last_used` is set to the simulation time for every required or prefetched cell. Cells idle for more than 5 s (`eviction_delay`) and not still building are erased; their bodies are removed and destroyed in one batch.
5. Writes `PhysicsStats::colliders_ms` (0 in fixed-clock runs), `terrain_cells` (active cells) and `terrain_triangles`.

**finish**: `clear()` waits for every running job, removes and destroys every cell body and forgets the cells.

Edge cases: kinematic and static bodies do not pull cells in; bodies that are not `RigidBody` components need `TerrainNeeds`. Cell bodies are added before the Jolt step, never during it.

## Parameters

None. Constants: `TerrainColliders::cell_cubes` 16, `cell_size` 64 m, `eviction_delay` 5 s, `TerrainCollidersSys::lookahead` 1 s.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [RigidBody](../components/RigidBody.md) | read | tick | dynamic bodies whose bounds need cells |
| [ChunkVolume](../components/ChunkVolume.md) | read | tick | reuses the densities of loaded chunks |
| [ChunkEmpty](../components/ChunkEmpty.md) | read | tick | cells of empty chunks are empty |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [PhysicsWorld](../components/PhysicsWorld.md) | create, readwrite | preinit, tick | body bounds, cell bodies |
| [PhysicsStats](../components/PhysicsStats.md) | create, write | preinit, tick | timing and counters |
| [TerrainGenerator](../components/TerrainGenerator.md) | read | preinit | shared generator (optional) |
| [FixedStepClock](../components/FixedStepClock.md) | create, read | tick | steps due, simulation time |
| [TerrainNeeds](../components/TerrainNeeds.md) | readwrite | tick | extra boxes, cleared (optional) |
| [RunArgs](../components/RunArgs.md) | read | tick | no prefetch, no timing in fixed-clock runs (optional) |
| [ChunkMap](../components/ChunkMap.md) | read | tick | loaded chunk of a cell (optional) |
| [tf::Executor](../components/tf_Executor.md) | read | tick | parallel build and prefetch (optional) |

## Side effects

- Adds and removes static Jolt `MeshShape` bodies.
- Runs CPU marching cubes in a waited taskflow and in background `silent_async` tasks that hold `shared_ptr`s to the generator and the table.
- Reads `resources/mclookup.bin` once.
- Warning `Terrain collider : ...` when Jolt refuses a mesh (the cell is then empty).
- Profiler zone `Build collider cell` per cell.

## Order and dependencies

- In the host's pre list after [RigidBody](RigidBody.md) (new bodies need their id) and the systems that fill `TerrainNeeds` (players), and right before [Physics](Physics.md), which takes the steps it planned for. Its preinit must come after [ChunkGenerator](ChunkGenerator.md)'s to share its generator.
- Its world counterpart is [WorldTerrain](WorldTerrain.md).
- Scenes: `base`, `forest`, `forest_herds`, `player_fps`, `player_horse`, `player_vr`, `vegetation_test`, `vr_roller`.

## Tests

- `T2.4 base system list` (`tests/unit/base_scene.cpp`).
- No unit test runs this system on its own; the captures of the terrain scenes with bodies (`player_fps`, `player_horse`, `player_vr`, `base_interactive`) exercise it.
- The `TerrainColliders` class itself is covered by `SR.11` (`tests/unit/sphere_roller.cpp`) through [WorldTerrain](WorldTerrain.md).
