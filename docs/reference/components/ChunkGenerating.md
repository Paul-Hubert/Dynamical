---
title: "ChunkGenerating"
kind: tag
generated: tools/gen_reference.py
header: "src/logic/terrain/chunk.h:62"
registered_as: ""
---
# ChunkGenerating

The chunk's densities are being computed on a worker thread.

| | |
|---|---|
| Kind | tag |
| Header | [`src/logic/terrain/chunk.h:62`](../../../src/logic/terrain/chunk.h#L62) |

## Description

While present the chunk is not destroyed by `Terrain` even if tagged `ChunkDestroying`.

## Lifecycle

Added by `ChunkGenerator` when it starts a job, removed when it collects it.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [Terrain](../systems/Terrain.md) |
| **RW** readwrite | [ChunkGenerator](../systems/ChunkGenerator.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [ChunkGenerator](../systems/ChunkGenerator.md) | system | Host | **RW** | view, emplace, remove | excluded from candidates; added when a job starts, removed when collected |
| [Terrain](../systems/Terrain.md) | system | Host | **R** | view | excluded: a chunk still being generated is not destroyed yet |

## Side effects of those systems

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

