---
title: "Plant"
kind: component
generated: tools/gen_reference.py
header: "src/logic/vegetation/vegetation.h:15"
registered_as: ""
---
# Plant

A plant of the vegetation library next to a Transform (uniform scale); drawn by VegetationPass.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/vegetation/vegetation.h:15`](../../../src/logic/vegetation/vegetation.h#L15) |

## Description

`lod` >= 0 forces a level of detail (clamped to the species' last), `Plant::volume` (-2) draws it from the baked volume of the species.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `species` | `uint32_t` | 0 | index in `VegetationLibrary::species` |
| `lod` | `int32_t` | -1 | -1: by distance; >= 0: fixed level; -2 (`volume`): baked volume |

## Lifecycle

Created by `Forest`, `VegetationScatter` (destroyed with their chunk) and `VegetationLineup`.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [CameraWalk](../systems/CameraWalk.md), [HerdWatch](../systems/HerdWatch.md), [Herds](../systems/Herds.md), [pass:vegetation](../systems/pass_vegetation.md), [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md), [renderer:RayScene](../systems/renderer_RayScene.md), [renderer:TreeShade](../systems/renderer_TreeShade.md) |
| **W** write | [Forest](../systems/Forest.md), [VegetationLineup](../systems/VegetationLineup.md), [VegetationScatter](../systems/VegetationScatter.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [CameraWalk](../systems/CameraWalk.md) | system | Host | **R** | view | Species of each plant for routing. |
| [Forest](../systems/Forest.md) | system | Host | **W** | emplace, destroy_entity | species index in the library |
| [HerdWatch](../systems/HerdWatch.md) | system | Host | **R** | view | trees whose crowns may hide the herd |
| [Herds](../systems/Herds.md) | system | Host | **R** | view | trees as trunks to walk round; storage size watched for changes |
| [VegetationLineup](../systems/VegetationLineup.md) | system | Host | **W** | emplace | species, and forced level of detail or volume for the copies |
| [VegetationScatter](../systems/VegetationScatter.md) | system | Host | **W** | emplace, destroy_entity | species index |
| [pass:vegetation](../systems/pass_vegetation.md) | pass |  | **R** | view | species index and forced lod (Plant::lod, Plant::volume) |
| [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md) | renderer |  | **R** | view | plants around the chunk: their air is traced |
| [renderer:RayScene](../systems/renderer_RayScene.md) | renderer |  | **R** | view | species of each plant |
| [renderer:TreeShade](../systems/renderer_TreeShade.md) | renderer |  | **R** | view, get, on_construct, on_destroy | species of each plant; signals track creation and destruction |

## Side effects of those systems

### [CameraWalk](../systems/CameraWalk.md)

- Reads vegetation species definitions and geometry from disk (once per species, on the main thread, during routing).
- Logs the chosen line, soil/herd scores and herds watched.
- Profiler: `profile::message` at start and end, `DY_FRAME_NAMED("Walk")` frames, a `Route the walk` zone.
- Ends the process (through `Input::EXIT`) with `exit`.

### [Forest](../systems/Forest.md)

- Creates plant entities (Transform + Plant) and destroys them with their chunk
- Reads `./resources/<definition>` and the vegetation library index (`resources/vegetation/library.json`)
- Logs a summary, warnings for unknown species, errors for a missing generator or a bad definition
- FastNoise2 sampling (field nodes) on the main thread

### [HerdWatch](../systems/HerdWatch.md)

- Moves the desktop camera (overrides PlayerControl)
- Logs the herd it chose

### [Herds](../systems/Herds.md)

- Creates and destroys animal entities as herds stream in and out around the viewer; destroys them all in finish
- Reads `resources/<definition>` (JSON) at init
- Deterministic per-cell PCG random draws seeded by `seed` and the cell
- Logs the definition summary (info), each spawned herd (debug), warnings for unusable members, errors for a bad definition

### [VegetationLineup](../systems/VegetationLineup.md)

- Creates plant entities at init
- Logs every plant position
- Reads the vegetation library index on first use

### [VegetationScatter](../systems/VegetationScatter.md)

- Creates and destroys plant entities
- Reads `resources/vegetation/library.json` on first use
- Logs the selected species, warnings for unknown ids

### [pass:vegetation](../systems/pass_vegetation.md)

- Taskflow jobs reading the species files and textures of resources/vegetation (VegetationLibrary directory)
- GPU uploads of geometry and textures on the main thread
- Logs each loaded species, errors for species/textures that cannot load
- Records indexed draws per instance and material, and 36-vertex volume boxes, into each target's command buffer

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

### [renderer:TreeShade](../systems/renderer_TreeShade.md)

- GPU uploads of a 4 MB R8 image whenever the shade changes
- Entt signal handlers on Plant

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/renderer/tree_shade.cpp:27`](../../../src/renderer/tree_shade.cpp#L27) | **R** | on_construct / on_destroy: crown shadow splats |
| [`src/renderer/lighting/ray_scene.cpp:525`](../../../src/renderer/lighting/ray_scene.cpp#L525) | **R** | plants in the rays |
| [`src/renderer/lighting/probe_volume.cpp:285`](../../../src/renderer/lighting/probe_volume.cpp#L285) | **R** | probes near plants |
| [`src/logic/animals/herd.cpp:351`](../../../src/logic/animals/herd.cpp#L351) | **R** | trunks the herds walk around |

