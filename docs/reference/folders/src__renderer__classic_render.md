---
title: "src/renderer/classic_render"
kind: folder
generated: tools/gen_reference.py
---
# `src/renderer/classic_render/`

The desktop render target: swapchain render pass and framebuffers, per-frame command buffer and view set, Camera-driven ViewUBO, optional SunVisibility, GPU pass timings and captures.

## How it fits together

`ClassicRender` is created by `Renderer` and driven by it: `prepare` (acquire, skipped when the window is hidden), `updateView` (main thread, reads Camera and RenderSettings), `record` (worker thread: scene passes, sun trace/composite with ray tracing, overlays), `present`. `ClRenderpass` owns the swapchain render pass (`getFinalRenderpass`), depth images and framebuffers.

## Files

| File | Role |
|---|---|
| [`classic_render.cpp`](../../../src/renderer/classic_render/classic_render.cpp) | ClassicRender implementation: per-frame resources, view UBO from Camera, recording of the desktop passes, gpu_times timestamps, capture readback, present |
| [`classic_render.h`](../../../src/renderer/classic_render/classic_render.h) | ClassicRender declaration |
| [`renderpass.cpp`](../../../src/renderer/classic_render/renderpass.cpp) | ClRenderpass: swapchain render pass (colour + scene depth/stencil format), depth images and framebuffers per swapchain image |
| [`renderpass.h`](../../../src/renderer/classic_render/renderpass.h) | ClRenderpass declaration |

## Systems implemented here

- [renderer:ClassicRender](../systems/renderer_ClassicRender.md): The desktop window render target: swapchain render pass, per-frame command buffer, view set and ViewUBO from the Camera, optional SunVisibility, GPU pass timings and frame capture.

