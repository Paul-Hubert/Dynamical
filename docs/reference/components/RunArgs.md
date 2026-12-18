---
title: "RunArgs"
kind: context
generated: tools/gen_reference.py
header: "src/scene/run_args.h:13"
registered_as: ""
---
# RunArgs

Process arguments (scene, mode, capture, probe...) parsed from key=value pairs.

| | |
|---|---|
| Kind | context |
| Header | [`src/scene/run_args.h:13`](../../../src/scene/run_args.h#L13) |

## Description

`deterministic()` = `fixed_frame_dt > 0` (captures and probes): fixed frame clock, synchronous terrain generation and planting, no collider prefetch, stopped sun.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `scene` | `std::string` | "" |  |
| `vars` | `std::vector<std::pair<std::string, std::string>>` |  | var.<name>=<value> |
| `mode` | `std::string` | "" |  |
| `threads` | `int` | 0 |  |
| `ticks` | `int64_t` | 0 | exit after n frames |
| `episodes` | `int` | 0 |  |
| `seed` | `int64_t` | 0 | worlds' base seed |
| `profile` | `bool` | false | start Tracy |
| `capture` | `std::string` | "" | capture script |
| `capture_dir` | `std::string` | "captures" |  |
| `fixed_frame_dt` | `double` | 0 | > 0: fixed frame clock |
| `window_hidden` | `bool` | false |  |
| `exit_after_capture` | `bool` | true |  |
| `gpu_times` | `bool` | false |  |
| `capture_window` | `bool` | false |  |
| `ray_tracing` | `bool` | true |  |
| `lighting` | `std::string` | "" | tier of both targets |
| `probe_rays` | `int` | -1 |  |
| `far_plants` | `std::string` | "" |  |
| `probe` | `std::string` | "" | probe csv |
| `probe_entities` | `std::string` | "RigidBody" |  |
| `probe_every` | `int` | 60 |  |

## Lifecycle

Emplaced in `Game::Game` (`src/view/game.cpp:52`).

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [ChunkGenerator](../systems/ChunkGenerator.md), [ControllersInput](../systems/ControllersInput.md), [Forest](../systems/Forest.md), [ModelWatcher](../systems/ModelWatcher.md), [Physics](../systems/Physics.md), [Sky](../systems/Sky.md), [TerrainColliders](../systems/TerrainColliders.md), [UI](../systems/UI.md), [renderer:ClassicRender](../systems/renderer_ClassicRender.md), [renderer:Renderer](../systems/renderer_Renderer.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [ChunkGenerator](../systems/ChunkGenerator.md) | system | Host | **R** | find | `deterministic()`: generate synchronously |
| [ControllersInput](../systems/ControllersInput.md) | system | Host | **R** | find | `deterministic()`. |
| [Forest](../systems/Forest.md) | system | Host | **R** | find | `deterministic()`: plant every chunk the frame it is generated |
| [ModelWatcher](../systems/ModelWatcher.md) | system | Host | **R** | find | host: `deterministic()` disables polling |
| [Physics](../systems/Physics.md) | system | Host | **R** | find | `deterministic()`: timings reported as 0 |
| [Sky](../systems/Sky.md) | system | Host | **R** | find | `deterministic()`: default day length 0 |
| [TerrainColliders](../systems/TerrainColliders.md) | system | Host | **R** | find | `deterministic()`: no prefetch, timings 0 |
| [UI](../systems/UI.md) | system | Host | **R** | find | `deterministic()`: fixed ImGui delta time. |
| [renderer:ClassicRender](../systems/renderer_ClassicRender.md) | renderer |  | **R** | find | gpu_times |
| [renderer:Renderer](../systems/renderer_Renderer.md) | renderer |  | **R** | find | lighting, probe_rays, far_plants, deterministic(); in Context: ray_tracing, window_hidden, gpu_times |

## Side effects of those systems

### [ChunkGenerator](../systems/ChunkGenerator.md)

- Schedules taskflow jobs (FastNoise2 sampling) on worker threads
- Busy-waits for workers in deterministic runs and in finish
- Tracy plot `Chunk jobs`, zones `Generate chunk`, `Wait for the chunks`

### [ControllersInput](../systems/ControllersInput.md)

- SDL game controller subsystem init/quit; opens the device.

### [Forest](../systems/Forest.md)

- Creates plant entities (Transform + Plant) and destroys them with their chunk
- Reads `./resources/<definition>` and the vegetation library index (`resources/vegetation/library.json`)
- Logs a summary, warnings for unknown species, errors for a missing generator or a bad definition
- FastNoise2 sampling (field nodes) on the main thread

### [ModelWatcher](../systems/ModelWatcher.md)

- Reads the filesystem (directory listings, file sizes and times) and ONNX files
- Creates ONNX Runtime sessions
- Writes context variables into world registries
- Logs loads, warnings and errors

### [Physics](../systems/Physics.md)

- Steps the Jolt physics system (on its job system thread pool)
- Destroys fallen entities
- Tracy plots `Physics steps`, `Active bodies`; zones `Physics step`, `Jolt update`, `Fixed steps before/after`

### [Sky](../systems/Sky.md)

- Replaces any existing `Sky` context variable at construction

### [TerrainColliders](../systems/TerrainColliders.md)

- Adds and removes static Jolt `MeshShape` bodies
- Runs taskflow jobs (required cells waited for, prefetched cells in the background)
- Reads `./resources/mclookup.bin` (MarchingCubes table) at construction
- Logs a warning when a mesh shape fails
- Tracy zone `Build collider cell`

### [UI](../systems/UI.md)

- Creates SDL system cursors and possibly the global ImGui context (constructor).
- Begins the global ImGui frame (`ImGui::NewFrame`).

### [renderer:ClassicRender](../systems/renderer_ClassicRender.md)

- Acquires and presents swapchain images
- GPU timestamp queries and logs of pass times (gpu_times)
- Host readback buffer for captures
- Records the desktop command buffer every frame (scene passes, sun rays and composite with ray tracing, overlays); GPU zone `Desktop`
- Logs a warning when gpu_times is asked and the graphics queue has no timestamps

### [renderer:Renderer](../systems/renderer_Renderer.md)

- Creates the SDL window, Vulkan instance/device, OpenXR session
- GPU submissions every frame (transfer, compute, one graphics submit), presents the swapchain, ends the OpenXR frame
- Taskflow: two recording tasks a frame
- Waits on fences (blocks when the GPU or the monitor is slower)
- Logs an error for unknown pass names

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/renderer/renderer.cpp:51`](../../../src/renderer/renderer.cpp#L51) | **R** | lighting overrides |
| [`src/renderer/context/swapchain.cpp:35`](../../../src/renderer/context/swapchain.cpp#L35) | **R** |  |

