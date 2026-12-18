---
title: "ChunkVolume"
kind: component
generated: tools/gen_reference.py
header: "src/logic/terrain/chunk.h:50"
registered_as: ""
---
# ChunkVolume

Density samples of a chunk that crosses the surface.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/terrain/chunk.h:50`](../../../src/logic/terrain/chunk.h#L50) |

## Description

67^3 floats (`chunk::num_values`, one sample of border on each side), `[x][z][y]` layout (`chunk::index`), > 0 is solid. Input of the GPU marching cubes, the terrain colliders, the forests and scattered plants, the probes.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `values` | `std::vector<float>` | empty | densities |

## Lifecycle

Emplaced by `ChunkGenerator` when a job finishes with a surface; destroyed with the chunk.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [CameraWalk](../systems/CameraWalk.md), [Forest](../systems/Forest.md), [TerrainColliders](../systems/TerrainColliders.md), [VegetationScatter](../systems/VegetationScatter.md), [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md) |
| **W** write | [ChunkGenerator](../systems/ChunkGenerator.md) |
| **RW** readwrite | [Terrain](../systems/Terrain.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [CameraWalk](../systems/CameraWalk.md) | system | Host | **R** | view | Chunks still waiting to be planted (excluded: `ChunkForest`, `ChunkDestroying`). |
| [ChunkGenerator](../systems/ChunkGenerator.md) | system | Host | **W** | emplace | density samples of a chunk crossing the surface |
| [Forest](../systems/Forest.md) | system | Host | **R** | view, get | densities: surface heights and slopes |
| [Terrain](../systems/Terrain.md) | system | Host | **RW** | view, get, destroy_entity | densities copied into the staging ring; destroyed with the chunk |
| [TerrainColliders](../systems/TerrainColliders.md) | system | Host | **R** | try_get | densities of a loaded chunk, copied into a collider job |
| [VegetationScatter](../systems/VegetationScatter.md) | system | Host | **R** | view, get | densities: surface and slope |
| [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md) | renderer |  | **R** | view, get, all_of | density samples for classifyProbes |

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

### [TerrainColliders](../systems/TerrainColliders.md)

- Adds and removes static Jolt `MeshShape` bodies
- Runs taskflow jobs (required cells waited for, prefetched cells in the background)
- Reads `./resources/mclookup.bin` (MarchingCubes table) at construction
- Logs a warning when a mesh shape fails
- Tracy zone `Build collider cell`

### [VegetationScatter](../systems/VegetationScatter.md)

- Creates and destroys plant entities
- Reads `resources/vegetation/library.json` on first use
- Logs the selected species, warnings for unknown ids

### [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md)

- Compute dispatches with ray queries every frame
- GPU uploads of brick classes and the index
- GPU memory for up to 8 pages of probe textures
- Logs the number of probe pages (and MB) each time a page is created

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/physics/terrain_colliders.cpp:70`](../../../src/physics/terrain_colliders.cpp#L70) | **R** | copied into collider cells |
| [`src/renderer/lighting/probe_volume.cpp:244`](../../../src/renderer/lighting/probe_volume.cpp#L244) | **R** | probes near the ground |

