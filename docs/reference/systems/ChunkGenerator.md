# ChunkGenerator

`ChunkGeneratorSys` · [`src/logic/systems/chunk_systems.cpp`](../../../src/logic/systems/chunk_systems.cpp) · scope Host · renderer no · folder [src/logic/systems](../folders/src/logic/systems/README.md)

Computes the density volume of each new chunk with the [TerrainGenerator](../components/TerrainGenerator.md) on the taskflow executor, nearest chunks to the camera first, and attaches the result: a [ChunkVolume](../components/ChunkVolume.md) for chunks crossing the surface (and a request for meshing), a [ChunkEmpty](../components/ChunkEmpty.md) for the rest. It also owns the host's terrain generator, which other systems share.

## Behaviour

**preinit** creates a `TerrainGenerator` (seed 1337) and emplaces it as the context variable `std::shared_ptr<TerrainGenerator>`. Systems that come after it in the scene ([TerrainColliders](TerrainColliders.md), [Forest](Forest.md), [VegetationLineup](VegetationLineup.md), herds, ground fields) find and share it.

**tick**

1. Reads `RunArgs::deterministic()` (a fixed frame clock: captures and probes). In that mode the tick is synchronous, see step 5.
2. **Collect** finished jobs: for each job whose `done` flag is set, if its entity is still valid it removes [ChunkGenerating](../components/ChunkGenerating.md), adds [ChunkGenerated](../components/ChunkGenerated.md), and then either moves the densities into a new [ChunkVolume](../components/ChunkVolume.md) and adds [ChunkMeshPending](../components/ChunkMeshPending.md) (the samples have both signs: the chunk crosses the surface), or adds a [ChunkEmpty](../components/ChunkEmpty.md) with the mean density. Jobs of destroyed entities are dropped.
3. If 16 jobs (`max_jobs`) are still running, returns.
4. **Start** jobs: candidates are the [ChunkC](../components/ChunkC.md) entities without `ChunkGenerated`, `ChunkGenerating` or `ChunkDestroying`, sorted by squared distance from the [Camera](../components/Camera.md) position (the origin without a camera; the VR rig is not considered). It starts `16 - running` of them (all of them in deterministic mode): each gets `ChunkGenerating`, and a `silent_async` task on the context's `tf::Executor` runs `TerrainGenerator::generate(pos, values, mean)`: 67³ samples (64 cubes + 1 + a border of one on each side), laid out `[x][z][y]`, `> 0` solid.
5. In deterministic mode the main thread waits for every job, then collects again, so what is loaded at frame N never depends on worker timing.

**finish** waits until every running job is done and drops them (the jobs own their data, but must not outlive the registry).

The density is `base_level + height_amplitude x heightNoise(x, z) - y + overhang_amplitude x noise3D(x, y, z)` (see [TerrainGenerator](../components/TerrainGenerator.md)): 60 m, 90 m, 1/700 per metre, 14 m, 1/90 per metre.

Edge cases: the system needs a `tf::Executor` context variable (it is read with `get`, which asserts when it is missing); simulation worlds do not use this system.

## Parameters

None.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [ChunkC](../components/ChunkC.md) | read | tick | candidates and their position |
| [ChunkGenerating](../components/ChunkGenerating.md) | create, remove | tick | a job is running for the chunk |
| [ChunkGenerated](../components/ChunkGenerated.md) | create, read | tick | result attached; excluded from candidates |
| [ChunkDestroying](../components/ChunkDestroying.md) | read | tick | excluded from candidates |
| [ChunkVolume](../components/ChunkVolume.md) | create | tick | densities of a surface chunk |
| [ChunkMeshPending](../components/ChunkMeshPending.md) | create | tick | asks the renderer's `Terrain` system to mesh it |
| [ChunkEmpty](../components/ChunkEmpty.md) | create | tick | all solid or all air, with the mean |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [TerrainGenerator](../components/TerrainGenerator.md) | create | preinit | `std::shared_ptr<TerrainGenerator>`, seed 1337 |
| [tf::Executor](../components/tf_Executor.md) | read | tick | runs the jobs (required) |
| [Camera](../components/Camera.md) | read | tick | orders the candidates (optional) |
| [RunArgs](../components/RunArgs.md) | read | tick | `deterministic()`: synchronous generation (optional) |

## Side effects

- Spawns up to 16 concurrent taskflow tasks (`silent_async`) that generate chunk densities (about 1.2 MB of floats each).
- Blocks the main thread in deterministic runs until every started job finishes, and in `finish`.
- Profiler: zones `Generate chunk` (per job, on the worker) and `Wait for the chunks`, plot `Chunk jobs`.

## Order and dependencies

- After [ChunkManager](ChunkManager.md), which creates the chunk entities.
- Before [Forest](Forest.md), [VegetationScatter](VegetationScatter.md), [VegetationLineup](VegetationLineup.md) and [TerrainColliders](TerrainColliders.md): they need the generator in their preinit or init (scene order is preinit order) and read the volumes.
- The renderer's `Terrain` system (post list) dispatches the marching cubes for `ChunkMeshPending` chunks and destroys `ChunkDestroying` ones, but not while they are `ChunkGenerating`.
- Scenes: the same as [ChunkManager](ChunkManager.md).

## Tests

- `T2.4 base system list` (`tests/unit/base_scene.cpp`).
- `FOREST.3` (`tests/unit/forest.cpp`) and `VEG.2` (`tests/unit/vegetation.cpp`) build chunk volumes with `TerrainGenerator::generate` directly, as the jobs do.
- Every terrain capture (`tests/capture/`) relies on its deterministic mode.
