---
title: "ChunkEmpty"
kind: component
generated: tools/gen_reference.py
header: "src/logic/terrain/chunk.h:56"
registered_as: ""
---
# ChunkEmpty

Every sample of the chunk is on the same side of the surface: nothing to mesh.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/terrain/chunk.h:56`](../../../src/logic/terrain/chunk.h#L56) |

## Description

Exclusive with `ChunkVolume`.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `mean` | `float` |  | mean density (> 0 solid, <= 0 air) |

## Lifecycle

Emplaced by `ChunkGenerator`; destroyed with the chunk.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [TerrainColliders](../systems/TerrainColliders.md) |
| **W** write | [ChunkGenerator](../systems/ChunkGenerator.md), [Terrain](../systems/Terrain.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [ChunkGenerator](../systems/ChunkGenerator.md) | system | Host | **W** | emplace | chunk entirely solid or entirely air, with the mean density |
| [Terrain](../systems/Terrain.md) | system | Host | **W** | destroy_entity | destroyed with the chunk |
| [TerrainColliders](../systems/TerrainColliders.md) | system | Host | **R** | all_of | a cell of an empty chunk has no collider |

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

### [TerrainColliders](../systems/TerrainColliders.md)

- Adds and removes static Jolt `MeshShape` bodies
- Runs taskflow jobs (required cells waited for, prefetched cells in the background)
- Reads `./resources/mclookup.bin` (MarchingCubes table) at construction
- Logs a warning when a mesh shape fails
- Tracy zone `Build collider cell`

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/physics/terrain_colliders.cpp:67`](../../../src/physics/terrain_colliders.cpp#L67) | **R** | empty collider cells |

