---
title: "VRRig"
kind: context
generated: tools/gen_reference.py
header: "src/logic/components/vr.h:12"
registered_as: ""
---
# VRRig

Where the VR play area (OpenXR stage space) sits in the world.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/components/vr.h:12`](../../../src/logic/components/vr.h#L12) |

## Description

`transform()` = translate(position) * rotateY(yaw): world from stage. A chunk load centre while a VR session runs.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `position` | `glm::vec3` | (0, 0, 0) | world position of the stage origin |
| `yaw` | `float` | 0 | radians about Y |
| `stick_locomotion` | `bool` | true | VRControl moves the rig with the left stick; off when a system drives it (VRRoller) |

## Lifecycle

Emplaced by `VRRender` (`src/renderer/vr_render/vr_render.cpp:25`); written by VRControl, VR players, DesktopView.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [ChunkManager](../systems/ChunkManager.md), [DebugMenu](../systems/DebugMenu.md), [pass:animals](../systems/pass_animals.md), [pass:vegetation](../systems/pass_vegetation.md), [renderer:Lights](../systems/renderer_Lights.md), [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md), [renderer:RayScene](../systems/renderer_RayScene.md) |
| **W** write | [PlayerControl](../systems/PlayerControl.md), [PlayerViewpoint](../systems/PlayerViewpoint.md) |
| **RW** readwrite | [VRControl](../systems/VRControl.md), [VRRoller](../systems/VRRoller.md), [renderer:VRRender](../systems/renderer_VRRender.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [ChunkManager](../systems/ChunkManager.md) | system | Host | **R** | find | `position`: second load centre while a VR session runs |
| [DebugMenu](../systems/DebugMenu.md) | system | Host | **R** | get | Play area position shown. |
| [PlayerControl](../systems/PlayerControl.md) | system | Host | **W** | get | Position and yaw set on R. |
| [PlayerViewpoint](../systems/PlayerViewpoint.md) | system | Host | **W** | find | yaw, position, stick_locomotion = false |
| [VRControl](../systems/VRControl.md) | system | Host | **RW** | get | Position (stick, ground height) and yaw (turn); `stick_locomotion` and `transform()` read. |
| [VRRoller](../systems/VRRoller.md) | system | Host | **RW** | find | `stick_locomotion` set false at init; `transform()` read; `position` written. |
| [pass:animals](../systems/pass_animals.md) | pass |  | **R** | find | headset eye in the world |
| [pass:vegetation](../systems/pass_vegetation.md) | pass |  | **R** | find | stage to world transform of the head |
| [renderer:Lights](../systems/renderer_Lights.md) | renderer |  | **R** | find | headset viewer placement |
| [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md) | renderer |  | **R** | find | headset placement |
| [renderer:RayScene](../systems/renderer_RayScene.md) | renderer |  | **R** | find | headset viewer placement |
| [renderer:VRRender](../systems/renderer_VRRender.md) | renderer |  | **RW** | emplace, get | emplaced at construction; transform() places the eyes in the world |

## Side effects of those systems

### [ChunkManager](../systems/ChunkManager.md)

- Creates chunk entities (`ChunkC`) every frame as the viewers move
- Marks far chunks for destruction (destroyed by `Terrain`)

### [DebugMenu](../systems/DebugMenu.md)

- ImGui window `Dynamical`.
- Creates torch entities and dynamic boxes with Jolt bodies on demand; destroys torch entities on demand.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

### [PlayerControl](../systems/PlayerControl.md)

- Toggles SDL relative mouse mode (global).

### [PlayerViewpoint](../systems/PlayerViewpoint.md)

_None._

### [VRControl](../systems/VRControl.md)

- Creates two hand entities with kinematic Jolt bodies (init).
- Creates a dynamic box entity with a Jolt body on each right-trigger press.
- Loads a glTF model (GPU upload by ModelManager).

### [VRRoller](../systems/VRRoller.md)

- Logs an error on invalid lean parameters.

### [pass:animals](../systems/pass_animals.md)

- Taskflow jobs reading the animal geometry and textures (AnimalLibrary directory, resources/animals)
- GPU uploads; compute dispatches (skinning) recorded in the frame's compute command buffer
- Logs loaded species, load errors, joint overflow
- Grows a GPU-only skinned vertex buffer for the shadow casters (the old one retired for NUM_FRAMES + 2 frames)
- Records indexed draws per instance and material into each target's command buffer

### [pass:vegetation](../systems/pass_vegetation.md)

- Taskflow jobs reading the species files and textures of resources/vegetation (VegetationLibrary directory)
- GPU uploads of geometry and textures on the main thread
- Logs each loaded species, errors for species/textures that cannot load
- Records indexed draws per instance and material, and 36-vertex volume boxes, into each target's command buffer

### [renderer:Lights](../systems/renderer_Lights.md)

- Writes a host-visible uniform buffer each frame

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

### [renderer:VRRender](../systems/renderer_VRRender.md)

- OpenXR session begin/end, xrWaitFrame (blocks to the headset's pace), xrEndFrame
- Logs session events
- Profiler frame `Headset`
- Acquires, waits and releases the per-eye OpenXR swapchain images
- Records the headset command buffer (per eye) every rendered frame

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/renderer/vr_render/vr_render.cpp:233`](../../../src/renderer/vr_render/vr_render.cpp#L233) | **R** | eye matrices |
| [`src/renderer/lighting/lights.cpp:70`](../../../src/renderer/lighting/lights.cpp#L70) | **R** | headset viewer |

