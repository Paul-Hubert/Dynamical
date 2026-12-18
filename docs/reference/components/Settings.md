---
title: "Settings"
kind: context
generated: tools/gen_reference.py
header: "src/logic/settings/settings.h:14"
registered_as: ""
---
# Settings

dynamical's settings, saved to ./config.7.json (Cereal JSON) and overridable with key=value arguments.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/settings/settings.h:14`](../../../src/logic/settings/settings.h#L14) |

## Description

Constructed from argc/argv: loads the config file (and writes it back), then applies the arguments. `grass_kind` and `ground_relief` are not saved. Only exists in `dynamical` (not in tests or dynamical_train).

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `window_width` | `int` | 0 |  |
| `window_height` | `int` | 0 |  |
| `fullscreen` | `bool` | true |  |
| `fps_max` | `int` | 60 |  |
| `username` | `std::string` | "John Doe" |  |
| `server_side` | `bool` | false |  |
| `client_side` | `bool` | false |  |
| `vr_mode` | `int` | 1 | 0 desktop only, 1 VR alongside when a headset is found |
| `spectator_mode` | `int` | 2 |  |
| `view_distance` | `int` | 768 | units: chunks are loaded within (ChunkManager); also set by the graphics level |
| `graphics` | `std::string` | "high" | level of resources/graphics.json |
| `grass_kind` | `std::string` | "" | one grass kind everywhere (not saved) |
| `ground_relief` | `float` | 1 | times the relief depth (not saved) |

## Lifecycle

Emplaced first in `Game::Game` (`src/view/game.cpp:37`); adjusted there for deterministic runs and the graphics level.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [ChunkManager](../systems/ChunkManager.md), [pass:grass](../systems/pass_grass.md), [pass:terrain](../systems/pass_terrain.md), [renderer:Renderer](../systems/renderer_Renderer.md) |
| **RW** readwrite | [DebugMenu](../systems/DebugMenu.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [ChunkManager](../systems/ChunkManager.md) | system | Host | **R** | find | `view_distance` (only in `dynamical`); default 768 otherwise |
| [DebugMenu](../systems/DebugMenu.md) | system | Host | **RW** | get | `view_distance` slider and preset; `vr_mode` shown. |
| [pass:grass](../systems/pass_grass.md) | pass |  | **R** | find | grass_kind (one kind everywhere) |
| [pass:terrain](../systems/pass_terrain.md) | pass |  | **R** | find | ground_relief scale of the relief depth (command line ground_relief=0 flattens it) |
| [renderer:Renderer](../systems/renderer_Renderer.md) | renderer |  | **R** | get | in Context: vr_mode (VRContext), window_width, window_height, fullscreen (Windu) |

## Side effects of those systems

### [ChunkManager](../systems/ChunkManager.md)

- Creates chunk entities (`ChunkC`) every frame as the viewers move
- Marks far chunks for destruction (destroyed by `Terrain`)

### [DebugMenu](../systems/DebugMenu.md)

- ImGui window `Dynamical`.
- Creates torch entities and dynamic boxes with Jolt bodies on demand; destroys torch entities on demand.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

### [pass:grass](../systems/pass_grass.md)

- Reads or writes ./resources/grass_raycast_<kind>.bin for the ten kinds (bakes on all cores when stale; logs times and the megabytes of the textures)
- GPU uploads: ~252 MB of ray textures at construction, one height-map layer per new chunk
- Logs an error when the ray layers exceed maxImageArrayLayers, a warning for an unknown grass_kind or an unwritable file
- Records one to three `drawIndirect` per chunk with a height layer into each target's command buffer

### [pass:terrain](../systems/pass_terrain.md)

- Reads resources/textures/grass.png and rock.jpg (legacy array, binding 0)
- Reads resources/ground/ground.json and its textures (via libraryResourceFile)
- Reads or writes ./resources/ground_relief_<mud|stones|sand>.bin (bakes the relief when stale, CPU heavy, logs the time)
- Taskflow jobs (texture decode) during construction
- GPU uploads of textures through Transfer
- Logs a warning when the ground textures are missing or a relief file cannot be written
- Descriptor writes of the material set (bindings 0-4) at construction
- Tracy zone `Decode ground texture` per decoded image
- Records one `drawIndirect` per ready chunk into each target's command buffer

### [renderer:Renderer](../systems/renderer_Renderer.md)

- Creates the SDL window, Vulkan instance/device, OpenXR session
- GPU submissions every frame (transfer, compute, one graphics submit), presents the swapchain, ends the OpenXR frame
- Taskflow: two recording tasks a frame
- Waits on fences (blocks when the GPU or the monitor is slower)
- Logs an error for unknown pass names

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/view/game.cpp:58`](../../../src/view/game.cpp#L58) | **W** | capture window size, graphics level view distance |
| [`src/renderer/context/windu.cpp:22`](../../../src/renderer/context/windu.cpp#L22) | **R** | window |
| [`src/renderer/context/vr_context.cpp:35`](../../../src/renderer/context/vr_context.cpp#L35) | **R** | vr_mode |
| [`src/renderer/passes/terrain_pass.cpp:343`](../../../src/renderer/passes/terrain_pass.cpp#L343) | **R** | ground_relief |

