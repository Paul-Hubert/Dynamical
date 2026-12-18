---
title: "ChunkGPU"
kind: component
generated: tools/gen_reference.py
header: "src/renderer/terrain/terrain_sys.h:25"
registered_as: ""
---
# ChunkGPU

GPU mesh slot of a chunk (vertex buffer + indirect draw command in TerrainBuffers).

| | |
|---|---|
| Kind | component |
| Header | [`src/renderer/terrain/terrain_sys.h:25`](../../../src/renderer/terrain/terrain_sys.h#L25) |

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `slot` | `uint32_t` |  | index into `TerrainBuffers::vertices` and the indirect buffer |

## Lifecycle

Set by `Terrain` when the chunk is meshed; cleared in its destructor; destroyed with the chunk.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [pass:grass](../systems/pass_grass.md), [pass:terrain](../systems/pass_terrain.md), [renderer:RayScene](../systems/renderer_RayScene.md), [renderer:SoilMaps](../systems/renderer_SoilMaps.md) |
| **RW** readwrite | [Terrain](../systems/Terrain.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Terrain](../systems/Terrain.md) | system | Host | **RW** | try_get, emplace_or_replace, erase | slot of the chunk's mesh; old slot queued for freeing; storage cleared (`reg.clear`) in the destructor |
| [pass:grass](../systems/pass_grass.md) | pass |  | **R** | view | mesh slot of a chunk: layer lookup, vertex buffer, indirect command |
| [pass:terrain](../systems/pass_terrain.md) | pass |  | **R** | view | the chunk's mesh slot: vertex buffer and indirect command index |
| [renderer:RayScene](../systems/renderer_RayScene.md) | renderer |  | **R** | view | slot; must match ChunkTriangles::slot |
| [renderer:SoilMaps](../systems/renderer_SoilMaps.md) | renderer |  | **R** | view | slot of the chunk (through ChunkLayers::update) |

## Side effects of those systems

### [Terrain](../systems/Terrain.md)

- GPU allocations (VMA) and Vulkan pipeline/descriptor creation
- Records compute dispatches, buffer updates and copies into the frame's compute command buffer
- Reads `./resources/mclookup.bin` and `./resources/shaders/marchingcubes.comp.glsl.spv`
- Destroys chunk entities
- Logs `Terrain : out of chunk slots`
- Tracy zone `Mesh chunks`, GPU zone `Marching cubes`, plot `Chunks meshed`

### [pass:grass](../systems/pass_grass.md)

- Reads or writes ./resources/grass_raycast_<kind>.bin for the ten kinds (bakes on all cores when stale; logs times and the megabytes of the textures)
- GPU uploads: ~252 MB of ray textures at construction, one height-map layer per new chunk
- Logs an error when the ray layers exceed maxImageArrayLayers, a warning for an unknown grass_kind or an unwritable file
- Records one to three `drawIndirect` per chunk with a height layer into each target's command buffer

### [pass:terrain](../systems/pass_terrain.md)

- Reads resources/textures/grass.png and rock.jpg (legacy array, binding 0)
- Reads resources/ground/ground.json and its textures (via libraryResourceFile)
- Reads or writes ./resources/ground_relief_<mud|stones|sand>.bin (bakes the relief when stale, CPU heavy, logs the time)
- Taskflow jobs (texture decode) during construction
- GPU uploads of textures through Transfer
- Logs a warning when the ground textures are missing or a relief file cannot be written
- Descriptor writes of the material set (bindings 0-4) at construction
- Tracy zone `Decode ground texture` per decoded image
- Records one `drawIndirect` per ready chunk into each target's command buffer

### [renderer:RayScene](../systems/renderer_RayScene.md)

- GPU acceleration structure builds and refits recorded in the compute command buffer each frame
- GPU memory allocations (scratch, structures, geometry table, instance buffers)
- Entt signal on ChunkTriangles destruction
- Tracy GPU zones `Ray scene`, `Build bottom structures`, `Build top structure`

### [renderer:SoilMaps](../systems/renderer_SoilMaps.md)

- GPU uploads of one 67² layer per baked chunk

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/renderer/terrain/chunk_layers.h:48`](../../../src/renderer/terrain/chunk_layers.h#L48) | **R** | per-chunk map layers (soil, grass heights) |
| [`src/renderer/lighting/ray_scene.cpp:243`](../../../src/renderer/lighting/ray_scene.cpp#L243) | **R** |  |

