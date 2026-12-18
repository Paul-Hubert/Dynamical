---
title: "RayMeshes"
kind: context
generated: tools/gen_reference.py
header: "src/renderer/lighting/ray_meshes.h:56"
registered_as: ""
---
# RayMeshes

Context variable (ray tracing): the meshes, plant volume boxes and alpha textures the passes give to the rays; ids are stable, nothing is removed.

| | |
|---|---|
| Kind | context |
| Header | [`src/renderer/lighting/ray_meshes.h:56`](../../../src/renderer/lighting/ray_meshes.h#L56) |

## Description

A `RayMesh` has a kind (Terrain, Solid, Plant, Volume), shared vertex/index buffers (made with `rayInputUsage`), vertex stride, first vertex/count and parts (index range, opaque or alpha-tested against a texture with a cutoff, colour, transmission). `texture(view, sampler)` registers a texture for binding 6 (max 512, -1 when full). A `RayBox` is a species volume (index of its textures, bounds min/size, voxel size). Main thread only.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `meshes` | `std::vector<RayMesh>` | {} | added by pass:model and pass:vegetation |
| `boxes` | `std::vector<RayBox>` | {} | added by PlantVolumes when a volume is baked |
| `textures` | `std::vector<vk::DescriptorImageInfo>` | {} | binding 6 of the view set (Context::ray_textures) |
| `max_textures` | `static constexpr uint32_t` | 512 |  |

## Lifecycle

Emplaced by RayScene's constructor, erased by its destructor. Its presence is how passes know ray tracing is on.

## Systems that touch it

| | Systems |
|---|---|
| **RW** readwrite | [pass:model](../systems/pass_model.md), [pass:vegetation](../systems/pass_vegetation.md), [renderer:PlantVolumes](../systems/renderer_PlantVolumes.md), [renderer:RayScene](../systems/renderer_RayScene.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [pass:model](../systems/pass_model.md) | pass |  | **RW** | find | with ray tracing: add() of each model's mesh |
| [pass:vegetation](../systems/pass_vegetation.md) | pass |  | **RW** | find | with ray tracing: adds the mesh of each loaded species and registers its leaf textures |
| [renderer:PlantVolumes](../systems/renderer_PlantVolumes.md) | renderer |  | **RW** | get | reads part colours of the species mesh; add(RayBox) on finish |
| [renderer:RayScene](../systems/renderer_RayScene.md) | renderer |  | **RW** | emplace, get, erase | meshes, boxes, textures given by the passes |

## Side effects of those systems

### [pass:model](../systems/pass_model.md)

- Vulkan descriptor set allocation and image views on the main thread
- One white texture upload at construction
- Descriptor set writes (one combined image sampler per material)
- Records one indexed draw per model part per instance into each target's command buffer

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

