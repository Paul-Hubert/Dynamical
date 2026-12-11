---
title: "ChunkMeshPending"
kind: tag
generated: tools/gen_reference.py
header: "src/logic/terrain/chunk.h:64"
registered_as: ""
---
# ChunkMeshPending

The chunk waits for a marching cubes dispatch.

| | |
|---|---|
| Kind | tag |
| Header | [`src/logic/terrain/chunk.h:64`](../../../src/logic/terrain/chunk.h#L64) |

## Lifecycle

Added by `ChunkGenerator` with the `ChunkVolume`; removed by `Terrain` once dispatched.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [CameraWalk](../systems/CameraWalk.md) |
| **W** write | [ChunkGenerator](../systems/ChunkGenerator.md) |
| **RW** readwrite | [Terrain](../systems/Terrain.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [CameraWalk](../systems/CameraWalk.md) | system | Host | **R** | view | Through `terrainReady`: chunks waiting for meshing. |
| [ChunkGenerator](../systems/ChunkGenerator.md) | system | Host | **W** | emplace | asks `TerrainSys` for a marching cubes dispatch |
| [Terrain](../systems/Terrain.md) | system | Host | **RW** | view, remove | chunks waiting for a dispatch; removed once dispatched |

## Side effects of those systems

### [CameraWalk](../systems/CameraWalk.md)

- Reads vegetation species definitions and geometry from disk (once per species, on the main thread, during routing).
- Logs the chosen line, soil/herd scores and herds watched.
- Profiler: `profile::message` at start and end, `DY_FRAME_NAMED("Walk")` frames, a `Route the walk` zone.
- Ends the process (through `Input::EXIT`) with `exit`.

### [ChunkGenerator](../systems/ChunkGenerator.md)

- Schedules taskflow jobs (FastNoise2 sampling) on worker threads
- Busy-waits for workers in deterministic runs and in finish
- Tracy plot `Chunk jobs`, zones `Generate chunk`, `Wait for the chunks`

### [Terrain](../systems/Terrain.md)

- GPU allocations (VMA) and Vulkan pipeline/descriptor creation
- Records compute dispatches, buffer updates and copies into the frame's compute command buffer
- Reads `./resources/mclookup.bin` and `./resources/shaders/marchingcubes.comp.glsl.spv`
- Destroys chunk entities
- Logs `Terrain : out of chunk slots`
- Tracy zone `Mesh chunks`, GPU zone `Marching cubes`, plot `Chunks meshed`

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/view/capture.cpp:213`](../../../src/view/capture.cpp#L213) | **R** | captures wait for meshing |

