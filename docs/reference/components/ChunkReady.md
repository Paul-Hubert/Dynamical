---
title: "ChunkReady"
kind: tag
generated: tools/gen_reference.py
header: "src/renderer/terrain/terrain_sys.h:29"
registered_as: ""
---
# ChunkReady

The chunk's mesh was computed in a submitted compute batch: drawable.

| | |
|---|---|
| Kind | tag |
| Header | [`src/renderer/terrain/terrain_sys.h:29`](../../../src/renderer/terrain/terrain_sys.h#L29) |

## Lifecycle

Set by `Terrain`; storage cleared in its destructor.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [DebugMenu](../systems/DebugMenu.md), [pass:grass](../systems/pass_grass.md), [pass:terrain](../systems/pass_terrain.md), [renderer:RayScene](../systems/renderer_RayScene.md), [renderer:SoilMaps](../systems/renderer_SoilMaps.md) |
| **W** write | [Terrain](../systems/Terrain.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [DebugMenu](../systems/DebugMenu.md) | system | Host | **R** | view | Count of meshed chunks. |
| [Terrain](../systems/Terrain.md) | system | Host | **W** | emplace_or_replace, erase | the mesh is drawable; storage cleared (`reg.clear`) in the destructor |
| [pass:grass](../systems/pass_grass.md) | pass |  | **R** | view | filter: drawable meshes only (also what ChunkLayers bakes for) |
| [pass:terrain](../systems/pass_terrain.md) | pass |  | **R** | view | filter: only meshes computed in a submitted compute batch are drawn |
| [renderer:RayScene](../systems/renderer_RayScene.md) | renderer |  | **R** | view | pending count (LightingStats::chunks_pending) |
| [renderer:SoilMaps](../systems/renderer_SoilMaps.md) | renderer |  | **R** | view | filter: drawable chunks get a map |

## Side effects of those systems

### [DebugMenu](../systems/DebugMenu.md)

- ImGui window `Dynamical`.
- Creates torch entities and dynamic boxes with Jolt bodies on demand; destroys torch entities on demand.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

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
| [`src/renderer/terrain/chunk_layers.h:48`](../../../src/renderer/terrain/chunk_layers.h#L48) | **R** |  |
| [`src/renderer/lighting/ray_scene.cpp:286`](../../../src/renderer/lighting/ray_scene.cpp#L286) | **R** | pending chunks |

