---
title: "RayPlantMeshes"
kind: context
generated: tools/gen_reference.py
header: "src/renderer/lighting/ray_meshes.h:95"
registered_as: ""
---
# RayPlantMeshes

Context variable (ray tracing): per vegetation species, its ray mesh, its volume box and its bounds.

| | |
|---|---|
| Kind | context |
| Header | [`src/renderer/lighting/ray_meshes.h:95`](../../../src/renderer/lighting/ray_meshes.h#L95) |

## Description

Indexed by `VegetationLibrary` species index.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `mesh` | `std::vector<int32_t>` | -1 per species | RayMeshes index of the most detailed level, -1 until loaded |
| `box` | `std::vector<int32_t>` | {} | RayMeshes::boxes index, -1 until its volume is baked |
| `min / max` | `std::vector<glm::vec3>` | {} | bounds of the most detailed level, plant space, metres |

## Lifecycle

Emplaced by pass:vegetation's constructor when RayMeshes exists; mesh/min/max written as species load (VegetationPass::finishJob); box by PlantVolumes::finish. Never erased explicitly.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [renderer:RayScene](../systems/renderer_RayScene.md) |
| **RW** readwrite | [pass:vegetation](../systems/pass_vegetation.md), [renderer:PlantVolumes](../systems/renderer_PlantVolumes.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [pass:vegetation](../systems/pass_vegetation.md) | pass |  | **RW** | emplace, get | emplaced with -1 per species; mesh, min, max of each species written when it loads |
| [renderer:PlantVolumes](../systems/renderer_PlantVolumes.md) | renderer |  | **RW** | find, get | reads mesh/min/max; writes box[species] |
| [renderer:RayScene](../systems/renderer_RayScene.md) | renderer |  | **R** | find | mesh and box of each species |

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

### [renderer:RayScene](../systems/renderer_RayScene.md)

- GPU acceleration structure builds and refits recorded in the compute command buffer each frame
- GPU memory allocations (scratch, structures, geometry table, instance buffers)
- Entt signal on ChunkTriangles destruction
- Tracy GPU zones `Ray scene`, `Build bottom structures`, `Build top structure`

