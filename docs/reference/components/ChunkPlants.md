---
title: "ChunkPlants"
kind: component
generated: tools/gen_reference.py
header: "src/logic/vegetation/vegetation_scatter.h:15"
registered_as: ""
---
# ChunkPlants

On a chunk: the plants VegetationScatter scattered on it; destroyed with the chunk.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/vegetation/vegetation_scatter.h:15`](../../../src/logic/vegetation/vegetation_scatter.h#L15) |

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `plants` | `std::vector<entt::entity>` | empty | plant entities |

## Lifecycle

Emplaced by `VegetationScatter`; its on_destroy hook destroys the plants.

## Systems that touch it

| | Systems |
|---|---|
| **W** write | [Terrain](../systems/Terrain.md) |
| **RW** readwrite | [VegetationScatter](../systems/VegetationScatter.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Terrain](../systems/Terrain.md) | system | Host | **W** | destroy_entity | destroyed with the chunk: VegetationScatter's hook destroys the plants |
| [VegetationScatter](../systems/VegetationScatter.md) | system | Host | **RW** | view, emplace, get, on_destroy | marks a scattered chunk and lists its plants; on_destroy destroys them |

## Side effects of those systems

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

