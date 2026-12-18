---
title: "VegetationStats"
kind: context
generated: tools/gen_reference.py
header: "src/logic/vegetation/vegetation.h:107"
registered_as: ""
---
# VegetationStats

Counters of VegetationPass for the debug menu and captures.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/vegetation/vegetation.h:107`](../../../src/logic/vegetation/vegetation.h#L107) |

## Description

Captures wait for `species_loading == 0`.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `plants` | `uint32_t` | 0 | Plant entities |
| `drawn` | `uint32_t` | 0 | instances drawn on the desktop target |
| `triangles` | `uint32_t` | 0 |  |
| `species_loaded` | `uint32_t` | 0 |  |
| `species_loading` | `uint32_t` | 0 | asked for, not drawn yet |

## Lifecycle

Emplaced and written by VegetationPass.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [CameraWalk](../systems/CameraWalk.md), [DebugMenu](../systems/DebugMenu.md) |
| **W** write | [pass:vegetation](../systems/pass_vegetation.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [CameraWalk](../systems/CameraWalk.md) | system | Host | **R** | find | Through `vegetationReady`. |
| [DebugMenu](../systems/DebugMenu.md) | system | Host | **R** | find | Vegetation statistics. |
| [pass:vegetation](../systems/pass_vegetation.md) | pass |  | **W** | emplace, get | rewritten every update: plants, drawn, triangles, species_loaded, species_loading |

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

### [pass:vegetation](../systems/pass_vegetation.md)

- Taskflow jobs reading the species files and textures of resources/vegetation (VegetationLibrary directory)
- GPU uploads of geometry and textures on the main thread
- Logs each loaded species, errors for species/textures that cannot load
- Records indexed draws per instance and material, and 36-vertex volume boxes, into each target's command buffer

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/view/capture.cpp:218`](../../../src/view/capture.cpp#L218) | **R** | waits for species |

