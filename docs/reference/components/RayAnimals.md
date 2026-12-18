---
title: "RayAnimals"
kind: context
generated: tools/gen_reference.py
header: "src/renderer/lighting/ray_meshes.h:116"
registered_as: ""
---
# RayAnimals

Context variable (ray tracing): the animals casting shadows this frame, their skinned positions in a GPU buffer.

| | |
|---|---|
| Kind | context |
| Header | [`src/renderer/lighting/ray_meshes.h:116`](../../../src/renderer/lighting/ray_meshes.h#L116) |

## Description

RayScene builds a structure per listed entity, refits it while it stays listed, and releases it when it is not.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `animals` | `std::vector<Animal>` | {} | entity, vertices (buffer, 4 floats a vertex), first_vertex, vertex_count, indices (shadow level, relative to its first vertex), index_count, matrix (model to world), color (default 0.3) |

## Lifecycle

Emplaced by pass:animals' constructor with ray tracing, rewritten in every AnimalPass::update, erased in its destructor.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [renderer:RayScene](../systems/renderer_RayScene.md) |
| **W** write | [pass:animals](../systems/pass_animals.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [pass:animals](../systems/pass_animals.md) | pass |  | **W** | emplace, find, erase | with ray tracing: emplaced at construction, cleared and refilled every update, erased in the destructor |
| [renderer:RayScene](../systems/renderer_RayScene.md) | renderer |  | **R** | find | animals skinned this frame |

## Side effects of those systems

### [pass:animals](../systems/pass_animals.md)

- Taskflow jobs reading the animal geometry and textures (AnimalLibrary directory, resources/animals)
- GPU uploads; compute dispatches (skinning) recorded in the frame's compute command buffer
- Logs loaded species, load errors, joint overflow
- Grows a GPU-only skinned vertex buffer for the shadow casters (the old one retired for NUM_FRAMES + 2 frames)
- Records indexed draws per instance and material into each target's command buffer

### [renderer:RayScene](../systems/renderer_RayScene.md)

- GPU acceleration structure builds and refits recorded in the compute command buffer each frame
- GPU memory allocations (scratch, structures, geometry table, instance buffers)
- Entt signal on ChunkTriangles destruction
- Tracy GPU zones `Ray scene`, `Build bottom structures`, `Build top structure`

