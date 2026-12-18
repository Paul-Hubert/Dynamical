---
title: "AnimalStats"
kind: context
generated: tools/gen_reference.py
header: "src/logic/animals/animal.h:189"
registered_as: ""
---
# AnimalStats

Context variable written by `AnimalPass` each frame: how many animals there are, drawn, their triangles and joints, species loaded and loading.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/animals/animal.h:189`](../../../src/logic/animals/animal.h#L189) |

## Description

Read by the debug menu (Animals section) and by captures, which wait for `species_loading == 0` (`animalsReady`).

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `animals` | `uint32_t` | 0 | `Animal` entities |
| `drawn` | `uint32_t` | 0 | drawn on the desktop target |
| `triangles` | `uint32_t` | 0 | triangles drawn |
| `joints` | `uint32_t` | 0 | skinning matrices sent this frame |
| `species_loaded` | `uint32_t` | 0 | species on the GPU |
| `species_loading` | `uint32_t` | 0 | asked for and not drawn yet: animals are missing |

## Lifecycle

Emplaced by `AnimalPass` (src/renderer/passes/animal_pass.cpp:53) and reset then filled every frame (src/renderer/passes/animal_pass.cpp:319).

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [CameraWalk](../systems/CameraWalk.md), [DebugMenu](../systems/DebugMenu.md) |
| **W** write | [pass:animals](../systems/pass_animals.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [CameraWalk](../systems/CameraWalk.md) | system | Host | **R** | find | Through `animalsReady`. |
| [DebugMenu](../systems/DebugMenu.md) | system | Host | **R** | find | Animal statistics. |
| [pass:animals](../systems/pass_animals.md) | pass |  | **W** | emplace, get | rewritten every update: animals, drawn, triangles, joints, species_loaded/loading |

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

### [pass:animals](../systems/pass_animals.md)

- Taskflow jobs reading the animal geometry and textures (AnimalLibrary directory, resources/animals)
- GPU uploads; compute dispatches (skinning) recorded in the frame's compute command buffer
- Logs loaded species, load errors, joint overflow
- Grows a GPU-only skinned vertex buffer for the shadow casters (the old one retired for NUM_FRAMES + 2 frames)
- Records indexed draws per instance and material into each target's command buffer

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/renderer/passes/animal_pass.cpp:319`](../../../src/renderer/passes/animal_pass.cpp#L319) | **W** | filled each frame |
| [`src/view/systems/debug_menu.cpp:213`](../../../src/view/systems/debug_menu.cpp#L213) | **R** | Animals section |
| [`src/view/capture.cpp:223`](../../../src/view/capture.cpp#L223) | **R** | `animalsReady`: captures wait for loading species |

