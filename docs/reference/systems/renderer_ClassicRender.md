---
title: "renderer:ClassicRender"
kind: renderer
generated: tools/gen_reference.py
class: "ClassicRender"
scope: ""
---
# renderer:ClassicRender

The desktop window render target: swapchain render pass, per-frame command buffer, view set and ViewUBO from the Camera, optional SunVisibility, GPU pass timings and frame capture.

| | |
|---|---|
| Kind | renderer |
| Class | `ClassicRender` |
| Needs renderer | yes |
| Sources | [`src/renderer/classic_render/classic_render.h:24`](../../../src/renderer/classic_render/classic_render.h#L24), [`src/renderer/classic_render/classic_render.cpp:125`](../../../src/renderer/classic_render/classic_render.cpp#L125), [`src/renderer/classic_render/classic_render.cpp:149`](../../../src/renderer/classic_render/classic_render.cpp#L149), [`src/renderer/classic_render/classic_render.cpp:172`](../../../src/renderer/classic_render/classic_render.cpp#L172) |

## Functionality

**Construction**: command pool, one command buffer, view set (`ctx.view_layout`, written with `writeViewSet(first = true)`), mapped `ViewUBO` and acquire semaphore per frame; one present semaphore per swapchain image. With `RunArgs::gpu_times` a timestamp query pool (16 queries a frame) if the queue supports timestamps (warning otherwise). With ray tracing a `SunVisibility` for the desktop target (src/renderer/classic_render/classic_render.cpp:79).

**prepare(frame)** (line 125): reads back the pass timings of the frame whose fence was waited; returns without acquiring when `Input::window_showing` is false (minimised window: `active()` is false and the frame is not recorded or presented); otherwise acquires a swapchain image.

**updateView(frame, time)** (line 149, main thread): from the `Camera` context variable, `view_projection = getProjection(aspect) * getView()`, position + time, `tree_shade` = `treeShadeView(reg)` (RenderSettings::tree_shade), inverse, previous view-projection and position (for SunVisibility's reprojection), `lighting` = `lightingView(reg, Desktop)` (traced range, sun rays, shadowed torches of `RenderSettings::lighting[0]`); `SunVisibility::beginFrame`; `ctx.writeViewSet` refreshes bindings 1 and 4-12.

**record(frame, passes)** (line 172, a taskflow worker): GPU profiler collect, `Desktop` GPU zone. Without ray tracing: one swapchain render pass with every non-overlay pass then overlays. With ray tracing: the scene passes in the SunVisibility scene pass, `trace` (sun rays + temporal resolve), then the swapchain pass with `composite`, then overlays (UI). Timestamps after each pass with gpu_times; a copy of the image to a host buffer when a capture was requested. `present()` presents with the image's semaphore.

## Lifecycle

### `record`

Worker thread: records every desktop pass (read only) (line 172).

### `construct`

Per-frame command buffers, view sets, UBOs, semaphores, optional query pool and SunVisibility; reads RunArgs::gpu_times.

### `prepare`

Reads Input::window_showing; acquires the swapchain image (src/renderer/classic_render/classic_render.cpp:125).

### `updateView`

Main thread: reads Camera, RenderSettings (via treeShadeView, lightingView), writes the ViewUBO and the view set (line 149).

### `present`

Presents the image (line 330).

## Expected behaviour

- A hidden or minimised window (Input::window_showing false) skips the desktop frame entirely.
- The first frame's previous view equals its current view (no history).
- GPU pass means are logged every 300 frames and at each capture with gpu_times=true.

## Ordering

Driven by `Renderer`: prepare in `Renderer::prepare`, updateView/record/present in `Renderer::render` after every pass update.

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Camera`](../components/Camera.md) | **R** (read) | get | projection, view, position of the desktop eye |
| [`Input`](../components/Input.md) | **R** (read) | find | window_showing |
| [`RenderSettings`](../components/RenderSettings.md) | **R** (read) | find | tree_shade strength and lighting[Desktop] tier, through treeShadeView / lightingView |
| [`RunArgs`](../components/RunArgs.md) | **R** (read) | find | gpu_times |

## Side effects

- Acquires and presents swapchain images
- GPU timestamp queries and logs of pass times (gpu_times)
- Host readback buffer for captures
- Records the desktop command buffer every frame (scene passes, sun rays and composite with ray tracing, overlays); GPU zone `Desktop`
- Logs a warning when gpu_times is asked and the graphics queue has no timestamps

## Tests

- captures tests/capture/*.capture.json

## See also

- [docs/profiling.md](../../profiling.md)
- [docs/lighting.md](../../lighting.md)

