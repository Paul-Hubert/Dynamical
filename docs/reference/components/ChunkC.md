---
title: "ChunkC"
kind: component
generated: tools/gen_reference.py
header: "src/logic/terrain/chunk.h:36"
registered_as: ""
---
# ChunkC

A marching cubes chunk: its integer chunk coordinates.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/terrain/chunk.h:36`](../../../src/logic/terrain/chunk.h#L36) |

## Description

A chunk is 64^3 cubes of 4 units (256 units a side). `origin()` = pos * 256, `center()` = origin + 128. The entity of a chunk collects lifecycle tags and data from several systems.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `pos` | `glm::ivec3` |  | chunk coordinates |

## Lifecycle

Created by `ChunkManager` (with an entry in `ChunkMap`); destroyed by `Terrain` after `ChunkDestroying`.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [CameraWalk](../systems/CameraWalk.md), [ChunkGenerator](../systems/ChunkGenerator.md), [DebugMenu](../systems/DebugMenu.md), [Forest](../systems/Forest.md), [VegetationScatter](../systems/VegetationScatter.md), [pass:grass](../systems/pass_grass.md), [pass:terrain](../systems/pass_terrain.md), [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md), [renderer:RayScene](../systems/renderer_RayScene.md), [renderer:SoilMaps](../systems/renderer_SoilMaps.md) |
| **RW** readwrite | [ChunkManager](../systems/ChunkManager.md), [Terrain](../systems/Terrain.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [CameraWalk](../systems/CameraWalk.md) | system | Host | **R** | view | Through `terrainReady`: chunks not yet generated. |
| [ChunkGenerator](../systems/ChunkGenerator.md) | system | Host | **R** | view, get | chunks to generate, their `pos` and `center()` |
| [ChunkManager](../systems/ChunkManager.md) | system | Host | **RW** | emplace, get, create_entity | creates one entity with `ChunkC(pos)` per missing chunk; reads `center()` of loaded chunks to decide unloading |
| [DebugMenu](../systems/DebugMenu.md) | system | Host | **R** | view | Count of loaded chunks. |
| [Forest](../systems/Forest.md) | system | Host | **R** | view, get | chunk origin |
| [Terrain](../systems/Terrain.md) | system | Host | **RW** | view, get, destroy_entity | chunk position: push constants and distance sort; chunk entities tagged `ChunkDestroying` are destroyed with every component they hold (`ChunkVolume`/`ChunkEmpty`, `ChunkGenerated`, `ChunkGPU`, `ChunkReady`, `ChunkForest`, `ChunkPlants`, ...), which fires their on_destroy hooks |
| [VegetationScatter](../systems/VegetationScatter.md) | system | Host | **R** | view, get | chunk position: seed and world position |
| [pass:grass](../systems/pass_grass.md) | pass |  | **R** | view, get | chunk coordinates for the height-map bake (update) and origin per draw (record) |
| [pass:terrain](../systems/pass_terrain.md) | pass |  | **R** | view, get | chunk position: origin on the ground pushed per draw |
| [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md) | renderer |  | **R** | view, get | chunk position and centre |
| [renderer:RayScene](../systems/renderer_RayScene.md) | renderer |  | **R** | view | chunk centre for the build order |
| [renderer:SoilMaps](../systems/renderer_SoilMaps.md) | renderer |  | **R** | get | chunk coordinates for the bake |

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

### [DebugMenu](../systems/DebugMenu.md)

- ImGui window `Dynamical`.
- Creates torch entities and dynamic boxes with Jolt bodies on demand; destroys torch entities on demand.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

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

### [renderer:SoilMaps](../systems/renderer_SoilMaps.md)

- GPU uploads of one 67² layer per baked chunk

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/renderer/terrain/soil_maps.cpp:56`](../../../src/renderer/terrain/soil_maps.cpp#L56) | **R** | chunk position of a soil map |
| [`src/renderer/lighting/ray_scene.cpp:243`](../../../src/renderer/lighting/ray_scene.cpp#L243) | **R** | chunk structures |

