---
title: "RayBake"
kind: context
generated: tools/gen_reference.py
header: "src/renderer/lighting/ray_meshes.h:88"
registered_as: ""
---
# RayBake

Context variable (ray tracing): a mesh to put alone in this frame's top level, seen only by bake rays (PlantVolumes asks, RayScene answers).

| | |
|---|---|
| Kind | context |
| Header | [`src/renderer/lighting/ray_meshes.h:88`](../../../src/renderer/lighting/ray_meshes.h#L88) |

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `mesh` | `int32_t` | -1 | RayMeshes index, -1 none |
| `origin` | `glm::vec3` | 0 | where its instance is placed (far under the world) |
| `placed` | `bool` | false | it is in this frame's top level (set by RayScene) |

## Lifecycle

Emplaced/erased with RayScene; written by PlantVolumes::prepare, `placed` by RayScene::gatherInstances, read by PlantVolumes::update.

## Systems that touch it

| | Systems |
|---|---|
| **RW** readwrite | [renderer:PlantVolumes](../systems/renderer_PlantVolumes.md), [renderer:RayScene](../systems/renderer_RayScene.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [renderer:PlantVolumes](../systems/renderer_PlantVolumes.md) | renderer |  | **RW** | get | writes mesh and origin; reads placed |
| [renderer:RayScene](../systems/renderer_RayScene.md) | renderer |  | **RW** | emplace, find, erase | reads mesh/origin, writes placed |

## Side effects of those systems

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

