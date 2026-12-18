---
title: "PlantInRays"
kind: tag
generated: tools/gen_reference.py
header: "src/renderer/lighting/ray_meshes.h:131"
registered_as: ""
---
# PlantInRays

Tag (ray tracing): the plant is its leaves in the rays (within the tier's plant geometry range of a viewer, left at 1.15x).

| | |
|---|---|
| Kind | tag |
| Header | [`src/renderer/lighting/ray_meshes.h:131`](../../../src/renderer/lighting/ray_meshes.h#L131) |

## Description

Hysteresis marker used by RayScene::gatherInstances: a plant enters below `plant_geometry_range` and leaves beyond 1.15 times it; outside it is the box of its species volume.

## Lifecycle

Emplaced/removed by RayScene::gatherInstances every frame as plants cross the range; cleared in RayScene's destructor.

## Systems that touch it

| | Systems |
|---|---|
| **RW** readwrite | [renderer:RayScene](../systems/renderer_RayScene.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [renderer:RayScene](../systems/renderer_RayScene.md) | renderer |  | **RW** | all_of, emplace, remove, erase | plants within the plant geometry range (hysteresis) |

## Side effects of those systems

### [renderer:RayScene](../systems/renderer_RayScene.md)

- GPU acceleration structure builds and refits recorded in the compute command buffer each frame
- GPU memory allocations (scratch, structures, geometry table, instance buffers)
- Entt signal on ChunkTriangles destruction
- Tracy GPU zones `Ray scene`, `Build bottom structures`, `Build top structure`

