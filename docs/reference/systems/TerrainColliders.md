# TerrainColliders

| | |
|---|---|
| Class | `dy::TerrainCollidersSys` (`src/physics/physics_sys.h`, `src/physics/physics_sys.cpp`), the work done by `dy::TerrainColliders` (`src/physics/terrain_colliders.h`, `src/physics/terrain_colliders.cpp`) |
| Registered | `src/scene/system_registry.cpp` — scope Host, needs renderer no |
| Params | none (`lookahead` = 1 s of motion prefetched, a constant) |
| Runs | host pre, after `RigidBody` and the systems that fill `TerrainNeeds`, immediately before `Physics` in the same frame (it predicts the steps `Physics` is about to take from the same `FixedStepClock`) |

## Purpose

Gives the host's dynamic bodies collision with the marching cubes terrain without meshing the whole world on the CPU:
the world is cut into fixed cells of 16³ marching cubes (64 m), and only the cells that bodies will touch during this
frame's physics steps are built (synchronously, before the step), plus those on their predicted path (in the
background).

## Behaviour

**preinit**: makes a `TerrainColliders` on the registry's `PhysicsWorld` (`physicsWorld()`), which loads the CPU
marching cubes table `./resources/mclookup.bin` (throws if missing) and takes the context's
`std::shared_ptr<TerrainGenerator>` (the `ChunkGenerator`'s, since its preinit ran first in the base scenes) or makes a
private default generator. Ensures `PhysicsStats` exists.

**tick(dt)**:

1. Reads and clears `TerrainNeeds::boxes` when the context has it (boxes under a player's legs, which have no body
   inside).
2. `steps = FixedStepClock::stepsFor(dt)`: the steps `Physics` will take this frame (same accumulator, at most 4). With
   no step, returns (the needs of the frame are dropped).
3. For every created dynamic `RigidBody`, under a no-lock read lock: its world bounds grown by `velocity × steps/60 s`
   and 1 m are **required**; grown by `velocity × 1 s` and 4 m they are **prefetch** bounds, except in fixed-clock
   runs (`RunArgs::deterministic()`), where nothing is prefetched. The `TerrainNeeds` boxes are added to the required
   ones.
4. `TerrainColliders::update(required, prefetch, sim_time)`:
   - Required cells: every cell overlapping a required box, sorted (x, y, z) and deduplicated so bodies are always
     added in the same order (deterministic simulation). A new cell gets a job; its samples are copied from the loaded
     chunk when `ChunkMap` has the chunk (`ChunkEmpty` marks the cell empty at once, `ChunkVolume` gives the 17³
     samples), else the job samples `TerrainGenerator::sample` itself, so collision works without chunks or the
     renderer. New jobs run in parallel on the `tf::Executor` and are waited for (inline in order without an
     executor). Each job meshes with shared vertices (`MarchingCubes::mesh`) and makes a Jolt `MeshShape`. Every
     required cell is then activated: a prefetched cell still building is waited for, an empty or failed mesh becomes
     `Empty`, otherwise a static body (static layer, friction 0.8) is created at `cell × 64 m`. `last_used` = now.
   - Prefetch cells (only with an executor): new ones get a job run with `silent_async`; their bodies are added only
     once required. `last_used` is raised to now.
   - Cells whose job is done move from Building to Built.
   - Eviction: cells not Building and unused for more than 5 s of simulation time are erased; the bodies of active
     ones are removed and destroyed in one batch.
5. `PhysicsStats`: `colliders_ms` (0 in fixed-clock runs), `terrain_cells` (active cells), `terrain_triangles`.

**finish**: `TerrainColliders::clear()` waits for running jobs and removes every cell body.

Failure modes: a Jolt mesh error logs `Terrain collider : ...` and leaves the cell empty. A prefetched cell that turns
required stalls the main thread until its job is done.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `PhysicsWorld` | context | RW | `physicsWorld()`, body locks, cell bodies created and removed |
| `PhysicsStats` | context | W | timings and counters |
| `FixedStepClock` | context | RW | find or emplace, `stepsFor`, `sim_time` |
| `TerrainNeeds` | context | RW | find, boxes read then cleared |
| `RunArgs` | context | R | find, `deterministic()` |
| `RigidBody` | component | R | view (created dynamic bodies) |
| `TerrainGenerator` | context | R | find (preinit, through the `TerrainColliders` constructor) |
| `ChunkMap` | context | R | find |
| `ChunkEmpty` | component | R | all_of |
| `ChunkVolume` | component | R | try_get |
| `Executor` | context | R | find (`tf::Executor`) |

## Side effects

- CPU marching cubes and Jolt mesh building on taskflow workers (Tracy zone `Build collider cell`), static Jolt bodies
  created, removed and destroyed.
- Reads `resources/mclookup.bin` at preinit.

## Interactions

- Must follow `RigidBody` (bodies created) and precede `Physics` in the same frame; both read the same
  `FixedStepClock` before `Physics` advances it.
- Player systems post `TerrainNeeds` boxes earlier in the frame.
- Worlds use `WorldTerrain` instead, on their own `PhysicsWorld`.

## Tests and scenes

`T2.4` (`tests/unit/base_scene.cpp`) checks its place in the base list; the class `TerrainColliders` is exercised by
`SR.11` (`tests/unit/sphere_roller.cpp`) through `WorldTerrain`, and by the terrain walker tests `TW.*`.
