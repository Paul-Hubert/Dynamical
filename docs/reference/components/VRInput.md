---
title: "VRInput"
kind: context
generated: tools/gen_reference.py
header: "src/logic/components/vr.h:33"
registered_as: ""
---
# VRInput

Headset and controller state written by the VR renderer after xrWaitFrame, in stage space.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/components/vr.h:33`](../../../src/logic/components/vr.h#L33) |

## Description

`hands[VRInput::left]` (0) and `hands[VRInput::right]` (1). Each `VRPose` has `valid`, `position`, `rotation`, `matrix()`.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `enabled` | `bool` | false | a headset is connected |
| `session_running` | `bool` | false | OpenXR session running (ChunkManager streams around the rig only then) |
| `focused` | `bool` | false |  |
| `head` | `VRPose` | invalid | stage space |
| `hands` | `VRInput::Hand[2]` |  | pose, linear/angular velocity (stage, m/s, rad/s), trigger, grip, thumbstick, trigger_pressed (rising edge), primary (A/X), primary_pressed, thumbstick_click |

## Lifecycle

Emplaced and written by `VRActions` (`src/renderer/vr_render/vr_input.cpp:22`).

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [ChunkManager](../systems/ChunkManager.md), [DebugMenu](../systems/DebugMenu.md), [VRControl](../systems/VRControl.md), [VRPlayerInput](../systems/VRPlayerInput.md), [VRRoller](../systems/VRRoller.md), [pass:animals](../systems/pass_animals.md), [pass:vegetation](../systems/pass_vegetation.md), [renderer:Lights](../systems/renderer_Lights.md), [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md), [renderer:RayScene](../systems/renderer_RayScene.md) |
| **RW** readwrite | [renderer:VRActions](../systems/renderer_VRActions.md), [renderer:VRRender](../systems/renderer_VRRender.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [ChunkManager](../systems/ChunkManager.md) | system | Host | **R** | find | `session_running`: whether the VR rig is a load centre |
| [DebugMenu](../systems/DebugMenu.md) | system | Host | **R** | find | Headset state. |
| [VRControl](../systems/VRControl.md) | system | Host | **R** | find | `enabled`, `session_running`, `focused`, head pose, thumbsticks, trigger edge, controller poses and linear velocity. |
| [VRPlayerInput](../systems/VRPlayerInput.md) | system | Host | **R** | find | `find<VRInput>()`: session_running, focused, head, hands (pose, velocities, grip, trigger, thumbstick, thumbstick_click, primary) |
| [VRRoller](../systems/VRRoller.md) | system | Host | **R** | find | Session state, head pose, left thumbstick, A press. |
| [pass:animals](../systems/pass_animals.md) | pass |  | **R** | find | session_running, head pose |
| [pass:vegetation](../systems/pass_vegetation.md) | pass |  | **R** | find | session_running, head pose |
| [renderer:Lights](../systems/renderer_Lights.md) | renderer |  | **R** | find | session_running, head pose |
| [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md) | renderer |  | **R** | find | headset viewer when the session runs |
| [renderer:RayScene](../systems/renderer_RayScene.md) | renderer |  | **R** | find | headset viewer |
| [renderer:VRActions](../systems/renderer_VRActions.md) | renderer |  | **RW** | emplace, get | head, hands[] (pose, velocities, trigger, grip, thumbstick, buttons and edges); reads focused and previous button states |
| [renderer:VRRender](../systems/renderer_VRRender.md) | renderer |  | **RW** | get | pollEvents writes focused and session_running (VRActions writes the poses) |

## Side effects of those systems

### [ChunkManager](../systems/ChunkManager.md)

- Creates chunk entities (`ChunkC`) every frame as the viewers move
- Marks far chunks for destruction (destroyed by `Terrain`)

### [DebugMenu](../systems/DebugMenu.md)

- ImGui window `Dynamical`.
- Creates torch entities and dynamic boxes with Jolt bodies on demand; destroys torch entities on demand.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

### [VRControl](../systems/VRControl.md)

- Creates two hand entities with kinematic Jolt bodies (init).
- Creates a dynamic box entity with a Jolt body on each right-trigger press.
- Loads a glTF model (GPU upload by ModelManager).

### [VRPlayerInput](../systems/VRPlayerInput.md)

_None._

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

### [renderer:VRActions](../systems/renderer_VRActions.md)

- OpenXR calls (xrSyncActions, xrLocateSpace)

### [renderer:VRRender](../systems/renderer_VRRender.md)

- OpenXR session begin/end, xrWaitFrame (blocks to the headset's pace), xrEndFrame
- Logs session events
- Profiler frame `Headset`
- Acquires, waits and releases the per-eye OpenXR swapchain images
- Records the headset command buffer (per eye) every rendered frame

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/renderer/vr_render/vr_input.cpp:22`](../../../src/renderer/vr_render/vr_input.cpp#L22) | **W** | emplaced and written every frame |
| [`src/renderer/lighting/lights.cpp:69`](../../../src/renderer/lighting/lights.cpp#L69) | **R** | headset viewer |

