---
title: "PlantRayTransforms"
kind: component
generated: tools/gen_reference.py
header: "src/renderer/lighting/ray_meshes.h:135"
registered_as: ""
---
# PlantRayTransforms

Cached top-level instance transforms of a plant (its mesh, and its species box over its bounds); plants do not move.

| | |
|---|---|
| Kind | component |
| Header | [`src/renderer/lighting/ray_meshes.h:135`](../../../src/renderer/lighting/ray_meshes.h#L135) |

## Description

Rows are the first three rows of the 4x4 matrix, as VkTransformMatrixKHR wants them.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `mesh` | `float[12]` |  | rows of Transform::matrix() |
| `box` | `float[12]` |  | rows of the matrix placing the unit box over the species bounds (RayBox min/size) |
| `boxed` | `int32_t` | -1 | RayBox index `box` was computed for |

## Lifecycle

Emplaced by RayScene::gatherInstances on every Transform + Plant without one; `box` recomputed when the species' box changes; cleared when RayScene is destroyed. A plant moved after it was emplaced keeps its old transform in the rays.

## Systems that touch it

| | Systems |
|---|---|
| **RW** readwrite | [renderer:RayScene](../systems/renderer_RayScene.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [renderer:RayScene](../systems/renderer_RayScene.md) | renderer |  | **RW** | view, emplace, erase | instance rows of each plant, computed once; box rows recomputed when the species box changes |

## Side effects of those systems

### [renderer:RayScene](../systems/renderer_RayScene.md)

- GPU acceleration structure builds and refits recorded in the compute command buffer each frame
- GPU memory allocations (scratch, structures, geometry table, instance buffers)
- Entt signal on ChunkTriangles destruction
- Tracy GPU zones `Ray scene`, `Build bottom structures`, `Build top structure`

