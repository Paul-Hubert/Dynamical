---
title: "VegetationLibrary"
kind: context
generated: tools/gen_reference.py
header: "src/logic/vegetation/vegetation.h:69"
registered_as: ""
---
# VegetationLibrary

Index of resources/vegetation (80 SpeedTree species): ids, names, categories, sizes, levels of detail.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/vegetation/vegetation.h:69`](../../../src/logic/vegetation/vegetation.h#L69) |

## Description

`vegetationLibrary(reg)` loads it from `vegetationDirectory()` (`./resources/vegetation`, else the source tree) on first use, empty with a warning when there is none. `find(id)`, `loadSpecies(i)` (species/<id>.json), `loadGeometry` (species/<id>.bin, 28-byte vertices).

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `directory` | `std::filesystem::path` |  | library folder |
| `species` | `std::vector<VegetationLibrary::Species>` | empty | id, name, category (ground/shrub/tree), height, radius, triangles, lods |

## Lifecycle

Emplaced on first use by Forest, VegetationScatter, VegetationLineup, VegetationPass, herds.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [CameraWalk](../systems/CameraWalk.md), [HerdWatch](../systems/HerdWatch.md), [Herds](../systems/Herds.md), [renderer:PlantVolumes](../systems/renderer_PlantVolumes.md), [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md), [renderer:TreeShade](../systems/renderer_TreeShade.md) |
| **RW** readwrite | [Forest](../systems/Forest.md), [VegetationLineup](../systems/VegetationLineup.md), [VegetationScatter](../systems/VegetationScatter.md), [pass:vegetation](../systems/pass_vegetation.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [CameraWalk](../systems/CameraWalk.md) | system | Host | **R** | find | Species sizes; `loadSpecies`/`loadGeometry` for branch reach. |
| [Forest](../systems/Forest.md) | system | Host | **RW** | find, emplace, get | loaded on first use; species ids, heights |
| [HerdWatch](../systems/HerdWatch.md) | system | Host | **R** | find | heights and crown radii of plant species |
| [Herds](../systems/Herds.md) | system | Host | **R** | find | species heights of the plants for the trunk list |
| [VegetationLineup](../systems/VegetationLineup.md) | system | Host | **RW** | find, emplace | loaded on first use; radius, lods, height, id of the species |
| [VegetationScatter](../systems/VegetationScatter.md) | system | Host | **RW** | find, emplace, get | loaded on first use; categories, ids and heights of the species |
| [pass:vegetation](../systems/pass_vegetation.md) | pass |  | **RW** | find, emplace, get | vegetationLibrary(reg) emplaces and loads it when absent; species defs copied to the worker |
| [renderer:PlantVolumes](../systems/renderer_PlantVolumes.md) | renderer |  | **R** | find | species id for the log |
| [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md) | renderer |  | **R** | find | species height/radius for the plant bounds |
| [renderer:TreeShade](../systems/renderer_TreeShade.md) | renderer |  | **R** | find | species height and radius |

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

### [renderer:PlantVolumes](../systems/renderer_PlantVolumes.md)

- Compute dispatches and blits in the frame's compute command buffer
- GPU image allocations per species
- Logs each baked volume
- Records the layout transition of the three 3D images of a new volume into the transfer command buffer (`start`)
- Descriptor set allocation and storage image writes per volume

### [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md)

- Compute dispatches with ray queries every frame
- GPU uploads of brick classes and the index
- GPU memory for up to 8 pages of probe textures
- Logs the number of probe pages (and MB) each time a page is created

### [renderer:TreeShade](../systems/renderer_TreeShade.md)

- GPU uploads of a 4 MB R8 image whenever the shade changes
- Entt signal handlers on Plant

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/renderer/passes/vegetation_pass.cpp`](../../../src/renderer/passes/vegetation_pass.cpp) | **R** | species to load |
| [`src/renderer/tree_shade.cpp`](../../../src/renderer/tree_shade.cpp) | **R** | crown sizes |
| [`src/logic/animals/herd.cpp`](../../../src/logic/animals/herd.cpp) | **R** | trunks to avoid |

