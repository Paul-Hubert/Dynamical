---
title: "TerrainBuffers"
kind: context
generated: tools/gen_reference.py
header: "src/renderer/terrain/terrain_sys.h:39"
registered_as: ""
---
# TerrainBuffers

GPU buffers of the chunk meshes, read by the terrain and grass passes.

| | |
|---|---|
| Kind | context |
| Header | [`src/renderer/terrain/terrain_sys.h:39`](../../../src/renderer/terrain/terrain_sys.h#L39) |

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `indirect` | `vk::Buffer` |  | one DrawIndirectCommand per slot |
| `indirect_stride` | `vk::DeviceSize` | 0 |  |
| `vertices` | `std::vector<vk::Buffer>` | empty | vertex buffer per slot (TerrainVertex, 32 bytes) |

## Lifecycle

Emplaced by `Terrain` init, slots appended as allocated, erased in its destructor.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [pass:grass](../systems/pass_grass.md), [pass:terrain](../systems/pass_terrain.md), [renderer:RayScene](../systems/renderer_RayScene.md), [renderer:SoilMaps](../systems/renderer_SoilMaps.md) |
| **RW** readwrite | [Terrain](../systems/Terrain.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Terrain](../systems/Terrain.md) | system | Host | **RW** | emplace, get, erase | emplaced in init; vertex buffer of each new slot appended; erased in the destructor |
| [pass:grass](../systems/pass_grass.md) | pass |  | **R** | find | slot count (update), vertex buffers and indirect buffer (record) |
| [pass:terrain](../systems/pass_terrain.md) | pass |  | **R** | find | indirect buffer, stride and per-slot vertex buffers |
| [renderer:RayScene](../systems/renderer_RayScene.md) | renderer |  | **R** | find | vertex buffer of each slot |
| [renderer:SoilMaps](../systems/renderer_SoilMaps.md) | renderer |  | **R** | find | number of slots |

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
| [`src/renderer/terrain/soil_maps.cpp:44`](../../../src/renderer/terrain/soil_maps.cpp#L44) | **R** | slot count |
| [`src/renderer/lighting/ray_scene.cpp:223`](../../../src/renderer/lighting/ray_scene.cpp#L223) | **R** | vertex buffers |

