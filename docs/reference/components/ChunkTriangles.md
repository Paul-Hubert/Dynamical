---
title: "ChunkTriangles"
kind: component
generated: tools/gen_reference.py
header: "src/renderer/terrain/terrain_sys.h:33"
registered_as: ""
---
# ChunkTriangles

Triangle count of the chunk's mesh, read back from the GPU a few frames later (ray tracing only).

| | |
|---|---|
| Kind | component |
| Header | [`src/renderer/terrain/terrain_sys.h:33`](../../../src/renderer/terrain/terrain_sys.h#L33) |

## Description

Valid only while `slot` equals the chunk's `ChunkGPU::slot`.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `count` | `uint32_t` | 0 | triangles |
| `slot` | `uint32_t` | 0 | slot of the mesh that was counted |

## Lifecycle

Set by `Terrain` `NUM_FRAMES` frames after meshing, removed on re-mesh.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [renderer:RayScene](../systems/renderer_RayScene.md) |
| **W** write | [Terrain](../systems/Terrain.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Terrain](../systems/Terrain.md) | system | Host | **W** | emplace_or_replace, remove, erase | triangle count read back (ray tracing); removed on re-mesh; storage cleared (`reg.clear`) in the destructor |
| [renderer:RayScene](../systems/renderer_RayScene.md) | renderer |  | **R** | view, get, all_of, on_destroy | triangle count and slot of the counted mesh; its destruction retires the chunk's structure |

## Side effects of those systems

### [Terrain](../systems/Terrain.md)

- GPU allocations (VMA) and Vulkan pipeline/descriptor creation
- Records compute dispatches, buffer updates and copies into the frame's compute command buffer
- Reads `./resources/mclookup.bin` and `./resources/shaders/marchingcubes.comp.glsl.spv`
- Destroys chunk entities
- Logs `Terrain : out of chunk slots`
- Tracy zone `Mesh chunks`, GPU zone `Marching cubes`, plot `Chunks meshed`

### [renderer:RayScene](../systems/renderer_RayScene.md)

- GPU acceleration structure builds and refits recorded in the compute command buffer each frame
- GPU memory allocations (scratch, structures, geometry table, instance buffers)
- Entt signal on ChunkTriangles destruction
- Tracy GPU zones `Ray scene`, `Build bottom structures`, `Build top structure`

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/renderer/lighting/ray_scene.cpp:42`](../../../src/renderer/lighting/ray_scene.cpp#L42) | **R** | bottom level structures per chunk; on_destroy hook |

