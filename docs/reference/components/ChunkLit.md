---
title: "ChunkLit"
kind: tag
generated: tools/gen_reference.py
header: "src/renderer/lighting/ray_scene.h:30"
registered_as: ""
---
# ChunkLit

Tag (ray tracing): the chunk's acceleration structure is in the scene the rays see, or the chunk has no triangle.

| | |
|---|---|
| Kind | tag |
| Header | [`src/renderer/lighting/ray_scene.h:30`](../../../src/renderer/lighting/ray_scene.h#L30) |

## Description

Chunks without it but with ChunkReady count in LightingStats::chunks_pending. ProbeVolume gives probe bricks only to ChunkLit chunks.

## Lifecycle

Emplaced by RayScene::updateChunks after queuing the build (or for an empty chunk); removed when the chunk lost ChunkTriangles (remeshed); cleared when RayScene is destroyed.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md) |
| **RW** readwrite | [renderer:RayScene](../systems/renderer_RayScene.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md) | renderer |  | **R** | view, all_of | only chunks in the rays get probes |
| [renderer:RayScene](../systems/renderer_RayScene.md) | renderer |  | **RW** | view, emplace, remove, erase | marks chunks whose structure is in the scene; removed when stale; cleared at destruction |

## Side effects of those systems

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

