---
title: "LightingStats"
kind: context
generated: tools/gen_reference.py
header: "src/logic/components/lighting_stats.h:10"
registered_as: ""
---
# LightingStats

What the ray traced lighting is doing, for the debug menu and for captures, which wait for settled().

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/components/lighting_stats.h:10`](../../../src/logic/components/lighting_stats.h#L10) |

## Description

Only there with ray tracing. Emplaced by `RayScene`; counters written by `RayScene`, `ProbeVolume`, `PlantVolumes`. `settled()` = no chunk, structure or probe pending.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `chunks_lit` | `uint32_t` | 0 | chunks with an acceleration structure |
| `chunks_pending` | `uint32_t` | 0 | meshed, not yet in the rays |
| `instances` | `uint32_t` | 0 | of the top level structure |
| `plants_near` | `uint32_t` | 0 | plants whose leaves are in the rays |
| `plants_far` | `uint32_t` | 0 | plants that are a box |
| `structures_pending` | `uint32_t` | 0 | species, models and animals waiting for their structure |
| `probes_pending` | `uint32_t` | 0 | probes of new bricks never traced |
| `probes_active` | `uint32_t` | 0 | probes traced |
| `bricks` | `uint32_t` | 0 | chunks with probes |
| `structure_bytes` | `uint64_t` | 0 | memory of the bottom level structures |

## Lifecycle

Emplaced by RayScene when ray tracing is enabled; lives with the registry.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [CameraWalk](../systems/CameraWalk.md), [DebugMenu](../systems/DebugMenu.md) |
| **W** write | [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md), [renderer:RayScene](../systems/renderer_RayScene.md) |
| **RW** readwrite | [renderer:PlantVolumes](../systems/renderer_PlantVolumes.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [CameraWalk](../systems/CameraWalk.md) | system | Host | **R** | find | Through `lightingReady` (`settled()`). |
| [DebugMenu](../systems/DebugMenu.md) | system | Host | **R** | find | Ray tracing statistics. |
| [renderer:PlantVolumes](../systems/renderer_PlantVolumes.md) | renderer |  | **RW** | get | structures_pending += species still to bake |
| [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md) | renderer |  | **W** | get | bricks, probes_pending, probes_active |
| [renderer:RayScene](../systems/renderer_RayScene.md) | renderer |  | **W** | emplace, get | chunks_lit, chunks_pending, structures_pending, structure_bytes (added per queued build), plants_near, plants_far, instances |

## Side effects of those systems

### [CameraWalk](../systems/CameraWalk.md)

- Reads vegetation species definitions and geometry from disk (once per species, on the main thread, during routing).
- Logs the chosen line, soil/herd scores and herds watched.
- Profiler: `profile::message` at start and end, `DY_FRAME_NAMED("Walk")` frames, a `Route the walk` zone.
- Ends the process (through `Input::EXIT`) with `exit`.

### [DebugMenu](../systems/DebugMenu.md)

- ImGui window `Dynamical`.
- Creates torch entities and dynamic boxes with Jolt bodies on demand; destroys torch entities on demand.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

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

### [renderer:RayScene](../systems/renderer_RayScene.md)

- GPU acceleration structure builds and refits recorded in the compute command buffer each frame
- GPU memory allocations (scratch, structures, geometry table, instance buffers)
- Entt signal on ChunkTriangles destruction
- Tracy GPU zones `Ray scene`, `Build bottom structures`, `Build top structure`

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/renderer/lighting/ray_scene.cpp:45`](../../../src/renderer/lighting/ray_scene.cpp#L45) | **W** | emplaced; chunk counters |
| [`src/renderer/lighting/probe_volume.cpp:318`](../../../src/renderer/lighting/probe_volume.cpp#L318) | **W** | probe counters |
| [`src/renderer/lighting/plant_volumes.cpp:170`](../../../src/renderer/lighting/plant_volumes.cpp#L170) | **W** | structures_pending |
| [`src/view/capture.cpp`](../../../src/view/capture.cpp) | **R** | captures wait for `settled()` |

