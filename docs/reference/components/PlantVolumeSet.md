---
title: "PlantVolumeSet"
kind: context
generated: tools/gen_reference.py
header: "src/renderer/lighting/ray_meshes.h:103"
registered_as: ""
---
# PlantVolumeSet

Context variable (ray tracing): the baked volume of each vegetation species, for the pass that draws far plants from it.

| | |
|---|---|
| Kind | context |
| Header | [`src/renderer/lighting/ray_meshes.h:103`](../../../src/renderer/lighting/ray_meshes.h#L103) |

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `species` | `std::vector<Volume>` | {} | per species: index (of its textures in bindings 10-12, -1 not baked), min (bounds corner, plant space), size (metres), voxel (metres a texel) |

## Lifecycle

Emplaced by PlantVolumes' constructor, an entry written when a species' bake finishes, erased by its destructor.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [pass:vegetation](../systems/pass_vegetation.md) |
| **W** write | [renderer:PlantVolumes](../systems/renderer_PlantVolumes.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [pass:vegetation](../systems/pass_vegetation.md) | pass |  | **R** | find | baked volume of each species: chooses the volume box and fills its push constants |
| [renderer:PlantVolumes](../systems/renderer_PlantVolumes.md) | renderer |  | **W** | emplace, get, erase | species[] index, bounds and voxel of each baked volume |

## Side effects of those systems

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

