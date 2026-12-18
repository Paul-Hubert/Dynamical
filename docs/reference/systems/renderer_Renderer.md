---
title: "renderer:Renderer"
kind: renderer
generated: tools/gen_reference.py
class: "Renderer"
scope: ""
---
# renderer:Renderer

Owns the Vulkan context, both render targets, the lighting helpers and the scene passes; prepare() waits and acquires, render() updates every helper and pass on the main thread, submits transfer -> compute -> graphics and records both targets in parallel.

| | |
|---|---|
| Kind | renderer |
| Class | `Renderer` |
| Needs renderer | yes |
| Sources | [`src/renderer/renderer.h:30`](../../../src/renderer/renderer.h#L30), [`src/renderer/renderer.cpp:33`](../../../src/renderer/renderer.cpp#L33), [`src/renderer/renderer.cpp:122`](../../../src/renderer/renderer.cpp#L122), [`src/renderer/renderer.cpp:142`](../../../src/renderer/renderer.cpp#L142), [`src/renderer/context/context.cpp:7`](../../../src/renderer/context/context.cpp#L7) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `passes` | string[] | [] | `renderer.passes` of the scene (RendererDef::passes): terrain, grass, vegetation, animals, model, ui, in draw order. `sky` is always added first; an unknown name logs an error. |
| `vr` | bool | true | `renderer.vr` of the scene: false sets `Settings::vr_mode = 0` before the Renderer is made (src/view/game.cpp:132). |

## Functionality

Created by `Game` (src/view/game.cpp:135) before any system, so systems find its context variables (`Context*`, `RenderSettings`, `ModelManager`, `SoilLayers`, `RayMeshes`, ...) in their constructors and init.

**Construction** (src/renderer/renderer.cpp:33). `Context ctx(reg)` builds in order `VRContext` (reads `Settings::vr_mode`; OpenXR picks the Vulkan extensions and GPU), `Windu` (SDL window from `Settings::window_width/height/fullscreen`, hidden with `RunArgs::window_hidden`), `Instance`, `Device` (ray queries unless `RunArgs::ray_tracing` is false), `GpuProfile`, `Transfer`, `Compute`, `Swapchain` (unthrottled present mode with a headset or `RunArgs::gpu_times`), and emplaces `Context*` (src/renderer/context/context.cpp:7), then creates the view set layout (set 0: bindings 0-3, and 4-12 with ray tracing). The Renderer creates the per-frame fences/semaphores, emplaces `ModelManager` and `RenderSettings` (EnTT's `emplace` keeps an existing one), applies the current `Graphics` preset (`applyGraphicsPreset`) and then the `RunArgs` overrides: `lighting=off|low|medium|high` sets every target's tier, `probe_rays`, `far_plants=volumes|rays|screen|...`. It then makes the helpers in this order: `Lights`, with ray tracing `RayScene`, `ProbeVolume`, `PlantVolumes`, then `TreeShade`, `SoilMaps`, `ClassicRender`, `VRRender` (which emplaces `VRRig` and, through `VRActions`, `VRInput`). Passes: `SkyPass` first, then each name of `desc.passes`. Each pass gets a pipeline per supported target, in the scene render pass (`getRenderpass()`, the SunVisibility pass with ray tracing) or for overlays in the final one.

**init()** flushes the startup uploads and waits for the device (src/renderer/renderer.cpp:113).

**prepare()** (line 122, start of every loop iteration): advances `ctx.frame_index` (NUM_FRAMES = 3), waits the frame's fence, `ClassicRender::prepare` (acquires the swapchain image unless `Input::window_showing` is false), `VRRender::prepare` (OpenXR events, xrWaitFrame/xrBeginFrame, `VRActions::sync` writes `VRInput`).

**render()** (line 142, after the systems ticked): time is wall time since start, or `FrameClock::time` when `RunArgs::deterministic()`. Main thread updates, in this order: `Lights::update` (LightsUBO from `Sky`, `PointLight`s), `TreeShade::update`, `SoilMaps::update`, every pass's `update(frame_index)`, then with ray tracing `PlantVolumes::prepare`, `RayScene::update`, `ProbeVolume::update`, `PlantVolumes::update`. Then it flushes the transfer queue (signals a semaphore if it had work), the compute queue (marching cubes from the `Terrain` system, ray scene builds, probes, skinning, plant bakes; waits on transfer), writes both targets' view UBOs (`updateView`, reads `Camera` / `VRRig`), records the desktop and headset command buffers concurrently on the `tf::Executor`, and submits both in one graphics submission that waits on the last of the transfer/compute semaphores that had work and on the swapchain acquire (desktop), signalling the present semaphore and the frame fence; then `VRRender::endFrame` and `ClassicRender::present`.

**Captures**: `requestCapture` before render, `takeCapture` after (waits the fence and reads back the swapchain copy). **finish()** waits idle, clears all `ModelC` and erases `ModelManager` before the device goes; the destructor destroys passes then helpers in reverse order.

## Lifecycle

### `preinit`

Empty (src/renderer/renderer.cpp:109).

### `init`

Called after the systems' init: flushes startup uploads (textures, fonts, models), waits idle (src/renderer/renderer.cpp:113).

### `finish`

Wait idle, `reg.clear<ModelC>()`, `reg.ctx().erase<ModelManager>()` (src/renderer/renderer.cpp:281).

### `construct`

Context (window, Vulkan, OpenXR; emplaces Context*), ModelManager, RenderSettings (+ Graphics preset + RunArgs overrides), helpers, passes and their pipelines (src/renderer/renderer.cpp:33).

### `prepare`

Each frame before the systems: wait fence, acquire desktop image, begin the OpenXR frame and sync VR input (src/renderer/renderer.cpp:122).

### `render`

Each frame after the systems: helper and pass updates, transfer/compute flush, view UBOs, parallel recording, one graphics submit, end XR frame, present (src/renderer/renderer.cpp:142).

## Expected behaviour

- Exists before every system of a rendered scene: Context*, RenderSettings and ModelManager are always in the context for them.
- RenderSettings = code defaults, then the Graphics preset, then lighting/probe_rays/far_plants of the command line.
- Pass updates always run on the main thread before any recording; desktop and headset recording run concurrently and only read.
- With deterministic runs the time of the frame comes from FrameClock, so captures are reproducible.
- With ray_tracing=false (or no GPU support) RayScene, ProbeVolume and PlantVolumes do not exist and their context variables are absent.

## Ordering

Game loop: `prepare()` -> systems pre_tick/post_tick -> `render()` (src/view/game.cpp:213-241). Created before the SystemSet; `finish()` after the systems' finish.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`ModelC`](../components/ModelC.md) | **W** (write) | erase | finish(): reg.clear<ModelC>() releases the GPU buffers before the device |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Context`](../components/Context.md) | **W** (write) | emplace | pointer to the renderer's Context, emplaced by the Context constructor |
| [`ModelManager`](../components/ModelManager.md) | **W** (write) | emplace, erase | emplaced in the constructor, erased in finish() |
| [`RenderSettings`](../components/RenderSettings.md) | **RW** (readwrite) | emplace | emplaced (kept if present), then preset and command-line overrides applied |
| [`Graphics`](../components/Graphics.md) | **R** (read) | find | presets and current level |
| [`RunArgs`](../components/RunArgs.md) | **R** (read) | find | lighting, probe_rays, far_plants, deterministic(); in Context: ray_tracing, window_hidden, gpu_times |
| [`Settings`](../components/Settings.md) | **R** (read) | get | in Context: vr_mode (VRContext), window_width, window_height, fullscreen (Windu) |
| [`FrameClock`](../components/FrameClock.md) | **R** (read) | get | time of the frame in deterministic runs |
| [`Executor`](../components/Executor.md) | **R** (read) | get | records the two targets in parallel |

## Side effects

- Creates the SDL window, Vulkan instance/device, OpenXR session
- GPU submissions every frame (transfer, compute, one graphics submit), presents the swapchain, ends the OpenXR frame
- Taskflow: two recording tasks a frame
- Waits on fences (blocks when the GPU or the monitor is slower)
- Logs an error for unknown pass names

## Tests

- LIGHT.* tests/unit/lighting.cpp
- GRAPHICS.* tests/unit/graphics.cpp
- captures tests/capture/*.capture.json

## See also

- [docs/lighting.md](../../lighting.md)
- [docs/graphics.md](../../graphics.md)
- [docs/profiling.md](../../profiling.md)

