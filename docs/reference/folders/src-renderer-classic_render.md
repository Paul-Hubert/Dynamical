# src/renderer/classic_render

The desktop window render target: swapchain image per frame, render pass and framebuffers, a command buffer, view UBO
and view set per frame slot, captures and optional pass timings.

## Files

| File | What |
|---|---|
| `classic_render.h`, `classic_render.cpp` | `ClassicRender`: `prepare` (acquire unless the window is hidden), `updateView` (ViewUBO from `Camera`), `record` (scene passes, sun visibility with ray tracing, overlays, profiler zones, timestamps), `present`, `requestCapture` / `readCapture` |
| `renderpass.h`, `renderpass.cpp` | `ClRenderpass`: the render pass of the swapchain images (colour + scene depth), one framebuffer and depth image per swapchain image |

## Main types and entry points

- `ClassicRender::getRenderpass()` (scene passes; `SunVisibility::scenePass()` with ray tracing), `getFinalRenderpass()` (overlays).
- `getCommandBuffer`, `getAcquireSemaphore`, `getPresentSemaphore`: used by `Renderer::render` for the shared submit.

## Docs

[renderer.desktop](../systems/renderer.desktop.md)
