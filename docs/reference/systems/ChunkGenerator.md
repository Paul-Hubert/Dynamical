# ChunkGenerator

| | |
|---|---|
| Class | `dy::ChunkGeneratorSys` (`src/logic/systems/chunk_systems.h`, `src/logic/systems/chunk_systems.cpp`) |
| Registered | `src/scene/system_registry.cpp` — scope Host, needs renderer no |
| Params | none |
| Runs | host pre, after `ChunkManager` (it consumes the chunks that system created this frame) and before `Forest`, `VegetationScatter`, `TerrainColliders` and the renderer's `TerrainSys` (host post) |

## Purpose

Computes the density samples of new chunks with the world's `TerrainGenerator` on the taskflow executor, nearest chunks
first, and marks each chunk with its result: `ChunkVolume` + `ChunkMeshPending` when the chunk crosses the surface,
`ChunkEmpty` otherwise. It also owns the host's `TerrainGenerator` context variable, which other systems use for
heights and densities without loaded chunks.

## Behaviour

**preinit**: makes a `TerrainGenerator` with the default seed (1337) and emplaces it as the context variable
`std::shared_ptr<TerrainGenerator>`. Every system that needs it in `init` (`Forest`, `VegetationLineup`) finds it there,
since all preinits run before any init.

**tick**:

1. `sync` = `RunArgs::deterministic()` (fixed frame clock: captures, probes).
2. `collect()`: for each finished job (`done` atomic), if its entity is still valid: remove `ChunkGenerating`, emplace
   `ChunkGenerated`, then either `ChunkVolume` (the samples, moved) and `ChunkMeshPending`, or `ChunkEmpty { mean }`.
   Jobs whose entity was destroyed are dropped. Finished jobs leave the list.
3. If 16 jobs (`max_jobs`) are still running, the tick ends.
4. Candidates: `view<ChunkC>` excluding `ChunkGenerated`, `ChunkGenerating` and `ChunkDestroying`, sorted by squared
   distance from the `Camera` position (the origin without a camera). Count = all candidates when `sync`, else
   `16 - running jobs`; a `partial_sort` puts that many first.
5. For each chosen chunk: emplace `ChunkGenerating`, make a job holding the entity and `ChunkC::pos`, and
   `silent_async` it on the `tf::Executor` context variable. The job calls `TerrainGenerator::generate(pos, values,
   mean)`, which samples 67³ densities in `[x][z][y]` layout starting one cube before the chunk origin and returns
   whether both signs occur.
6. When `sync`, the main thread spins (`std::this_thread::yield`) until every job is done, then collects again: what is
   loaded at frame N never depends on worker timing.

**finish**: waits for every running job and clears the list (jobs own their data, but must not outlive the registry).

Edge cases: a chunk destroyed while its job runs is not touched when the job completes. `ChunkDestroying` chunks that
are still generating keep their `ChunkGenerating` tag until collected, which is what keeps `TerrainSys` from destroying
them under a worker.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `TerrainGenerator` | context | W | emplace `std::shared_ptr<TerrainGenerator>` (preinit) |
| `RunArgs` | context | R | find |
| `Camera` | context | R | find |
| `Executor` | context | R | get (`tf::Executor`, required) |
| `ChunkC` | component | R | view, get |
| `ChunkGenerating` | tag | RW | view exclude, emplace, remove |
| `ChunkGenerated` | tag | RW | view exclude, emplace |
| `ChunkDestroying` | tag | R | view exclude |
| `ChunkVolume` | component | W | emplace |
| `ChunkMeshPending` | tag | W | emplace |
| `ChunkEmpty` | component | W | emplace |

## Side effects

- Up to 16 FastNoise2 generation tasks at a time on the taskflow worker threads (Tracy zone `Generate chunk`, plot
  `Chunk jobs`).
- Blocks the main thread in fixed-clock runs (`Wait for the chunks`) and in `finish`.

## Interactions

- Needs `ChunkManager` to create the chunk entities, and the host's `tf::Executor` (emplaced by `Game`).
- Hands `ChunkVolume` + `ChunkMeshPending` to `TerrainSys` (marching cubes on the GPU), `ChunkVolume` to `Forest`,
  `VegetationScatter`, `TerrainColliders` (copied samples) and the probes; `ChunkEmpty` to `TerrainColliders`.
- `Forest` and `VegetationLineup` log an error or do nothing without its `TerrainGenerator`.

## Tests and scenes

Covered indirectly by `T2.4` (`tests/unit/base_scene.cpp`), the captures of the terrain scenes, and the forest and
vegetation tests (`FOREST.3`, `VEG.2`), which build chunk volumes with the same `TerrainGenerator::generate`.
