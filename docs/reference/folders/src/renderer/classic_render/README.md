# src/renderer/classic_render

The desktop render target: the window's swapchain, its render pass and framebuffers, and per frame in flight a command buffer, a view set and a `ViewUBO`.

## Files

| File | What it is |
|---|---|
| [`classic_render.h`](../../../../../../src/renderer/classic_render/classic_render.h), [`classic_render.cpp`](../../../../../../src/renderer/classic_render/classic_render.cpp) | `ClassicRender`: `prepare()` acquires the swapchain image (skipped when `Input::window_showing` is false), `updateView()` writes the `ViewUBO` from the `Camera` and calls `Context::writeViewSet`, `record()` records every pass that supports the desktop, `present()`; captures (`requestCapture`, `readCapture`); `gpu_times=true` timestamps per pass, logged every 300 frames and at each capture |
| [`renderpass.h`](../../../../../../src/renderer/classic_render/renderpass.h), [`renderpass.cpp`](../../../../../../src/renderer/classic_render/renderpass.cpp) | `ClRenderpass`: the render pass of the swapchain images (colour + depth with the scene depth format), one framebuffer and depth image per swapchain image |

## Recording

1. `gpu_profile.collect()`, GPU zone "Desktop".
2. With ray tracing (`SunVisibility lit`): `lit->beginScene`, every non-overlay pass, `lit->endScene`, `lit->trace` (zone "Sun rays (desktop)"), then the swapchain render pass with `lit->composite` (zone "Composite (desktop)"). Without: the swapchain render pass with every non-overlay pass.
3. The overlay passes (the UI) in the swapchain render pass.
4. With a capture requested: copy of the swapchain image to a mapped buffer (image `ePresentSrcKHR` -> `eTransferSrcOptimal` and back).

Each pass is recorded inside a CPU zone `record <pass> (desktop)` and a GPU zone `<pass> (desktop)` (`PassZones`).

## ECS access

| What | Access | When | Note |
|---|---|---|---|
| `Camera` (context) | read | `updateView` | `get`: required; projection, view, position |
| `Input` (context) | read | `prepare` | `find`: `window_showing` |
| `RunArgs` (context) | read | constructor | `find`: `gpu_times` |
| `RenderSettings` (context) | read | `updateView` | through `treeShadeView()` and `lightingView()` |

`ViewUBO::previous_view_projection` and `previous_position` hold the camera of the frame before (the first frame repeats the current one); `position.w` is the time `Renderer::render` passes (`FrameClock::time` in deterministic runs).

## Around it

Parent: [src/renderer](../README.md). The headset counterpart is [vr_render](../vr_render/README.md); [lighting](../lighting/README.md) holds `SunVisibility`. Docs: [lighting](../../../../../lighting.md), [profiling](../../../../../profiling.md).
