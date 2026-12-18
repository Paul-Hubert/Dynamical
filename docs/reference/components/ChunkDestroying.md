---
title: "ChunkDestroying"
kind: tag
generated: tools/gen_reference.py
header: "src/logic/terrain/chunk.h:65"
registered_as: ""
---
# ChunkDestroying

The chunk is out of view distance; destroyed once the GPU and the workers are done with it.

| | |
|---|---|
| Kind | tag |
| Header | [`src/logic/terrain/chunk.h:65`](../../../src/logic/terrain/chunk.h#L65) |

## Description

Systems exclude such chunks from new work.

## Lifecycle

Added by `ChunkManager`; the entity is destroyed by `Terrain` when it has no `ChunkGenerating`.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [CameraWalk](../systems/CameraWalk.md), [ChunkGenerator](../systems/ChunkGenerator.md), [Forest](../systems/Forest.md), [VegetationScatter](../systems/VegetationScatter.md), [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md), [renderer:RayScene](../systems/renderer_RayScene.md) |
| **W** write | [ChunkManager](../systems/ChunkManager.md) |
| **RW** readwrite | [Terrain](../systems/Terrain.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [CameraWalk](../systems/CameraWalk.md) | system | Host | **R** | view | Exclude filter (also in `terrainReady`). |
| [ChunkGenerator](../systems/ChunkGenerator.md) | system | Host | **R** | view | excluded from candidates |
| [ChunkManager](../systems/ChunkManager.md) | system | Host | **W** | emplace_or_replace | tag put on chunks out of range; `TerrainSys` destroys them |
| [Forest](../systems/Forest.md) | system | Host | **R** | view | excluded |
| [Terrain](../systems/Terrain.md) | system | Host | **RW** | view, destroy_entity | selects chunks to destroy (and destroys them), excludes them from meshing |
| [VegetationScatter](../systems/VegetationScatter.md) | system | Host | **R** | view | excluded |
| [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md) | renderer |  | **R** | view, all_of | exclude / release |
| [renderer:RayScene](../systems/renderer_RayScene.md) | renderer |  | **R** | view | exclude filter |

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

### [ChunkManager](../systems/ChunkManager.md)

- Creates chunk entities (`ChunkC`) every frame as the viewers move
- Marks far chunks for destruction (destroyed by `Terrain`)

### [Forest](../systems/Forest.md)

- Creates plant entities (Transform + Plant) and destroys them with their chunk
- Reads `./resources/<definition>` and the vegetation library index (`resources/vegetation/library.json`)
- Logs a summary, warnings for unknown species, errors for a missing generator or a bad definition
- FastNoise2 sampling (field nodes) on the main thread

### [Terrain](../systems/Terrain.md)

- GPU allocations (VMA) and Vulkan pipeline/descriptor creation
- Records compute dispatches, buffer updates and copies into the frame's compute command buffer
- Reads `./resources/mclookup.bin` and `./resources/shaders/marchingcubes.comp.glsl.spv`
- Destroys chunk entities
- Logs `Terrain : out of chunk slots`
- Tracy zone `Mesh chunks`, GPU zone `Marching cubes`, plot `Chunks meshed`

### [VegetationScatter](../systems/VegetationScatter.md)

- Creates and destroys plant entities
- Reads `resources/vegetation/library.json` on first use
- Logs the selected species, warnings for unknown ids

### [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md)

- Compute dispatches with ray queries every frame
- GPU uploads of brick classes and the index
- GPU memory for up to 8 pages of probe textures
- Logs the number of probe pages (and MB) each time a page is created

### [renderer:RayScene](../systems/renderer_RayScene.md)

- GPU acceleration structure builds and refits recorded in the compute command buffer each frame
- GPU memory allocations (scratch, structures, geometry table, instance buffers)
- Entt signal on ChunkTriangles destruction
- Tracy GPU zones `Ray scene`, `Build bottom structures`, `Build top structure`

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/renderer/lighting/ray_scene.cpp:243`](../../../src/renderer/lighting/ray_scene.cpp#L243) | **R** | excluded |
| [`src/renderer/lighting/probe_volume.cpp:234`](../../../src/renderer/lighting/probe_volume.cpp#L234) | **R** | bricks freed |

