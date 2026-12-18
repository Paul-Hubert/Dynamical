---
title: "Graphics"
kind: context
generated: tools/gen_reference.py
header: "src/logic/settings/graphics.h:41"
registered_as: ""
---
# Graphics

The levels of resources/graphics.json and the one applied.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/settings/graphics.h:41`](../../../src/logic/settings/graphics.h#L41) |

## Description

Each `GraphicsPreset`: view distance, ray tracing, lighting per target, probe rays, far plants, textures, relief, grass layers/shadow/see through, LOD bias, normal maps, subsurface, streaming. `applyGraphicsPreset` writes them into `RenderSettings`.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `presets` | `std::vector<GraphicsPreset>` | empty | from cheapest |
| `current` | `int` | -1 | -1: the defaults of the code |

## Lifecycle

Emplaced in `Game::Game` (`src/view/game.cpp:79`).

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [renderer:Renderer](../systems/renderer_Renderer.md) |
| **RW** readwrite | [DebugMenu](../systems/DebugMenu.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [DebugMenu](../systems/DebugMenu.md) | system | Host | **RW** | find | Presets listed; `current` set on selection. |
| [renderer:Renderer](../systems/renderer_Renderer.md) | renderer |  | **R** | find | presets and current level |

## Side effects of those systems

### [DebugMenu](../systems/DebugMenu.md)

- ImGui window `Dynamical`.
- Creates torch entities and dynamic boxes with Jolt bodies on demand; destroys torch entities on demand.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

### [renderer:Renderer](../systems/renderer_Renderer.md)

- Creates the SDL window, Vulkan instance/device, OpenXR session
- GPU submissions every frame (transfer, compute, one graphics submit), presents the swapchain, ends the OpenXR frame
- Taskflow: two recording tasks a frame
- Waits on fences (blocks when the GPU or the monitor is slower)
- Logs an error for unknown pass names

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/renderer/renderer.cpp:48`](../../../src/renderer/renderer.cpp#L48) | **R** | applied to RenderSettings |
| [`src/view/systems/debug_menu.cpp:50`](../../../src/view/systems/debug_menu.cpp#L50) | **RW** | Graphics list |

