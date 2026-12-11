---
title: "FrameClock"
kind: context
generated: tools/gen_reference.py
header: "src/logic/components/frame_clock.h:10"
registered_as: ""
---
# FrameClock

Frame time of the main loop, written before the systems tick.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/components/frame_clock.h:10`](../../../src/logic/components/frame_clock.h#L10) |

## Description

With `RunArgs::fixed_frame_dt` the dt is fixed and `time = frame * dt`: nothing reads the wall clock (captures, probes).

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `dt` | `double` | 0 | seconds of this frame |
| `time` | `double` | 0 | seconds since start |
| `frame` | `uint64_t` | 0 | 1 for the first frame |

## Lifecycle

Emplaced in `Game::Game` (`src/view/game.cpp:94`), written by the main loop every frame.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [AnimalAgentView](../systems/AnimalAgentView.md), [renderer:Renderer](../systems/renderer_Renderer.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AnimalAgentView](../systems/AnimalAgentView.md) | system | Host | **R** | find | Frame number for the CSV log. |
| [renderer:Renderer](../systems/renderer_Renderer.md) | renderer |  | **R** | get | time of the frame in deterministic runs |

## Side effects of those systems

### [AnimalAgentView](../systems/AnimalAgentView.md)

- Creates host entities (one skin per world, 800 chequer tiles with `marks`).
- Loads the animal library from disk (preinit) and logs.
- Writes a CSV file every frame with `log`.
- ImGui window `Animal`.

### [renderer:Renderer](../systems/renderer_Renderer.md)

- Creates the SDL window, Vulkan instance/device, OpenXR session
- GPU submissions every frame (transfer, compute, one graphics submit), presents the swapchain, ends the OpenXR frame
- Taskflow: two recording tasks a frame
- Waits on fences (blocks when the GPU or the monitor is slower)
- Logs an error for unknown pass names

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/view/game.cpp:183`](../../../src/view/game.cpp#L183) | **W** | every frame |
| [`src/renderer/renderer.cpp:150`](../../../src/renderer/renderer.cpp#L150) | **R** | shader time in deterministic runs |

