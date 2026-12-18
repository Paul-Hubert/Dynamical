---
title: "Camera"
kind: context
generated: tools/gen_reference.py
header: "src/logic/components/camera.h:13"
registered_as: ""
---
# Camera

The free flying camera of the desktop window.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/components/camera.h:13`](../../../src/logic/components/camera.h#L13) |

## Description

World Y up, yaw 0 looks toward -Z; `forward()`, `right()`, `getView()`, `getProjection(aspect)` (Vulkan clip space: depth 0..1, Y flipped). Also the load centre of chunk streaming and the priority centre of generation and meshing.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `position` | `glm::vec3` | (0, 150, 0) | metres |
| `yaw` | `float` | 0 | radians |
| `pitch` | `float` | -0.4 | radians |
| `fov` | `float` | 70 degrees | vertical field of view, radians |
| `near_plane` | `float` | 0.1 | metres |
| `far_plane` | `float` | 3000 | metres |
| `sprinting` | `bool` | false | PlayerControl |

## Lifecycle

Emplaced by `PlayerControl` preinit (or a player body); written by PlayerControl, CameraWalk, DesktopView/PlayerViewpoint and other camera systems.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [BoxThrower](../systems/BoxThrower.md), [ChunkGenerator](../systems/ChunkGenerator.md), [ChunkManager](../systems/ChunkManager.md), [DebugMenu](../systems/DebugMenu.md), [Herds](../systems/Herds.md), [Terrain](../systems/Terrain.md), [Torch](../systems/Torch.md), [pass:animals](../systems/pass_animals.md), [pass:vegetation](../systems/pass_vegetation.md), [renderer:ClassicRender](../systems/renderer_ClassicRender.md), [renderer:Lights](../systems/renderer_Lights.md), [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md), [renderer:RayScene](../systems/renderer_RayScene.md) |
| **W** write | [AnimalAgentView](../systems/AnimalAgentView.md), [AnimalLineup](../systems/AnimalLineup.md), [AnimalWalkers](../systems/AnimalWalkers.md), [FixedCamera](../systems/FixedCamera.md), [GaitView](../systems/GaitView.md), [PlayerViewpoint](../systems/PlayerViewpoint.md), [SandboxWatch](../systems/SandboxWatch.md), [WalkerView](../systems/WalkerView.md) |
| **RW** readwrite | [CameraWalk](../systems/CameraWalk.md), [DesktopRoller](../systems/DesktopRoller.md), [HerdWatch](../systems/HerdWatch.md), [PlayerControl](../systems/PlayerControl.md), [SphereView](../systems/SphereView.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AnimalAgentView](../systems/AnimalAgentView.md) | system | Host | **W** | get | Position, yaw, pitch when `camera`. |
| [AnimalLineup](../systems/AnimalLineup.md) | system | Host | **W** | find | position, yaw and pitch set at init when `camera` |
| [AnimalWalkers](../systems/AnimalWalkers.md) | system | Host | **W** | find | placed in front of the row at init (`camera`), and each tick orbits the followed walker (`follow`) |
| [BoxThrower](../systems/BoxThrower.md) | system | Host | **R** | get | Position and forward direction. |
| [CameraWalk](../systems/CameraWalk.md) | system | Host | **RW** | get | Read for the default line at init; position/yaw/pitch written every tick. |
| [ChunkGenerator](../systems/ChunkGenerator.md) | system | Host | **R** | find | `position`: generation priority |
| [ChunkManager](../systems/ChunkManager.md) | system | Host | **R** | find | `position`: first load centre |
| [DebugMenu](../systems/DebugMenu.md) | system | Host | **R** | get | Position shown; where torches and dropped boxes go. |
| [DesktopRoller](../systems/DesktopRoller.md) | system | Host | **RW** | find | Yaw and `right()` read; position written. |
| [FixedCamera](../systems/FixedCamera.md) | system | Host | **W** | get | Position, yaw and pitch at init. |
| [GaitView](../systems/GaitView.md) | system | Host | **W** | get | Position, yaw, pitch when `camera`. |
| [HerdWatch](../systems/HerdWatch.md) | system | Host | **RW** | find | position read for choosing; position, yaw, pitch written |
| [Herds](../systems/Herds.md) | system | Host | **R** | find | the viewer position when no `centre` param |
| [PlayerControl](../systems/PlayerControl.md) | system | Host | **RW** | emplace, get | Created in preinit; position/yaw/pitch/sprinting written every tick. |
| [PlayerViewpoint](../systems/PlayerViewpoint.md) | system | Host | **W** | find, emplace, get | position, yaw, pitch |
| [SandboxWatch](../systems/SandboxWatch.md) | system | Host | **W** | get | Position, yaw, pitch. |
| [SphereView](../systems/SphereView.md) | system | Host | **RW** | get, find | Written when following; read to hide the dots from inside. |
| [Terrain](../systems/Terrain.md) | system | Host | **R** | find | `position`: meshing priority |
| [Torch](../systems/Torch.md) | system | Host | **R** | find | `position`, `forward()`, `right()` of the desktop camera |
| [WalkerView](../systems/WalkerView.md) | system | Host | **W** | get | Position, yaw, pitch when `camera`. |
| [pass:animals](../systems/pass_animals.md) | pass |  | **R** | find | desktop eye |
| [pass:vegetation](../systems/pass_vegetation.md) | pass |  | **R** | find | desktop eye: position, fov, forward |
| [renderer:ClassicRender](../systems/renderer_ClassicRender.md) | renderer |  | **R** | get | projection, view, position of the desktop eye |
| [renderer:Lights](../systems/renderer_Lights.md) | renderer |  | **R** | find | desktop viewer position |
| [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md) | renderer |  | **R** | find | viewer |
| [renderer:RayScene](../systems/renderer_RayScene.md) | renderer |  | **R** | find | build order and desktop viewer |

## Side effects of those systems

### [AnimalAgentView](../systems/AnimalAgentView.md)

- Creates host entities (one skin per world, 800 chequer tiles with `marks`).
- Loads the animal library from disk (preinit) and logs.
- Writes a CSV file every frame with `log`.
- ImGui window `Animal`.

### [AnimalLineup](../systems/AnimalLineup.md)

- Creates one entity per animal at init (never destroyed)
- Loads every selected species' files at init
- Logs the origin and each animal's position; warns about unknown ids
- Moves the desktop camera

### [AnimalWalkers](../systems/AnimalWalkers.md)

- Creates one entity per walker at init (never destroyed by the system)
- Logs each walker (species, clip, speed, radius, position) and warnings for unknown or walkless ids
- Moves the desktop camera

### [BoxThrower](../systems/BoxThrower.md)

- Creates a dynamic box entity with a Jolt body per click.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

### [CameraWalk](../systems/CameraWalk.md)

- Reads vegetation species definitions and geometry from disk (once per species, on the main thread, during routing).
- Logs the chosen line, soil/herd scores and herds watched.
- Profiler: `profile::message` at start and end, `DY_FRAME_NAMED("Walk")` frames, a `Route the walk` zone.
- Ends the process (through `Input::EXIT`) with `exit`.

### [ChunkGenerator](../systems/ChunkGenerator.md)

- Schedules taskflow jobs (FastNoise2 sampling) on worker threads
- Busy-waits for workers in deterministic runs and in finish
- Tracy plot `Chunk jobs`, zones `Generate chunk`, `Wait for the chunks`

### [ChunkManager](../systems/ChunkManager.md)

- Creates chunk entities (`ChunkC`) every frame as the viewers move
- Marks far chunks for destruction (destroyed by `Terrain`)

### [DebugMenu](../systems/DebugMenu.md)

- ImGui window `Dynamical`.
- Creates torch entities and dynamic boxes with Jolt bodies on demand; destroys torch entities on demand.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

### [DesktopRoller](../systems/DesktopRoller.md)

- Logs an error on invalid lean parameters.

### [FixedCamera](../systems/FixedCamera.md)

_None._

### [GaitView](../systems/GaitView.md)

- Creates and reuses host marker entities (destroyed at finish).
- ImGui window `Gait`.

### [HerdWatch](../systems/HerdWatch.md)

- Moves the desktop camera (overrides PlayerControl)
- Logs the herd it chose

### [Herds](../systems/Herds.md)

- Creates and destroys animal entities as herds stream in and out around the viewer; destroys them all in finish
- Reads `resources/<definition>` (JSON) at init
- Deterministic per-cell PCG random draws seeded by `seed` and the cell
- Logs the definition summary (info), each spawned herd (debug), warnings for unusable members, errors for a bad definition

### [PlayerControl](../systems/PlayerControl.md)

- Toggles SDL relative mouse mode (global).

### [PlayerViewpoint](../systems/PlayerViewpoint.md)

_None._

### [SandboxWatch](../systems/SandboxWatch.md)

_None._

### [SphereView](../systems/SphereView.md)

- Creates up to 5 host entities (destroyed at finish).
- ImGui window `Sphere roller`; collapses other windows on first use.

### [Terrain](../systems/Terrain.md)

- GPU allocations (VMA) and Vulkan pipeline/descriptor creation
- Records compute dispatches, buffer updates and copies into the frame's compute command buffer
- Reads `./resources/mclookup.bin` and `./resources/shaders/marchingcubes.comp.glsl.spv`
- Destroys chunk entities
- Logs `Terrain : out of chunk slots`
- Tracy zone `Mesh chunks`, GPU zone `Marching cubes`, plot `Chunks meshed`

### [Torch](../systems/Torch.md)

- Creates one entity at init, destroys it at finish

### [WalkerView](../systems/WalkerView.md)

- ImGui window `Walker`.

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

### [renderer:ClassicRender](../systems/renderer_ClassicRender.md)

- Acquires and presents swapchain images
- GPU timestamp queries and logs of pass times (gpu_times)
- Host readback buffer for captures
- Records the desktop command buffer every frame (scene passes, sun rays and composite with ray tracing, overlays); GPU zone `Desktop`
- Logs a warning when gpu_times is asked and the graphics queue has no timestamps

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

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/renderer/classic_render/classic_render.cpp:151`](../../../src/renderer/classic_render/classic_render.cpp#L151) | **R** | desktop view and projection |
| [`src/renderer/lighting/lights.cpp:68`](../../../src/renderer/lighting/lights.cpp#L68) | **R** | viewer position |
| [`src/renderer/lighting/ray_scene.cpp:239`](../../../src/renderer/lighting/ray_scene.cpp#L239) | **R** | viewer position |

