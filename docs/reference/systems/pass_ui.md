---
title: "pass:ui"
kind: pass
generated: tools/gen_reference.py
class: "UIPass"
scope: ""
---
# pass:ui

Renders the Dear ImGui draw data on the desktop window, as an overlay after the scene (and after the sun composite with ray tracing).

| | |
|---|---|
| Kind | pass |
| Class | `UIPass` |
| Needs renderer | yes |
| Sources | [`src/renderer/passes/ui_pass.h:18`](../../../src/renderer/passes/ui_pass.h#L18), [`src/renderer/passes/ui_pass.cpp:27`](../../../src/renderer/passes/ui_pass.cpp#L27), [`src/renderer/passes/ui_pass.cpp:104`](../../../src/renderer/passes/ui_pass.cpp#L104), [`src/renderer/passes/ui_pass.cpp:135`](../../../src/renderer/passes/ui_pass.cpp#L135) |

## Functionality

Listed as `"ui"` in `renderer.passes`. Desktop only (`supports(Desktop)`), and an overlay (`overlay() == true`): its pipeline is made for `ClassicRender::getFinalRenderpass()` and it is recorded in the swapchain render pass after the composite (src/renderer/classic_render/classic_render.cpp:172).

**Construction** (src/renderer/passes/ui_pass.cpp:27): creates the ImGui context if none exists (dark style), adds the default font, disables the ini file, uploads the font atlas and its descriptor set, and allocates one host-visible vertex/index buffer pair per frame in flight.

**update()** (line 104, main thread): calls `ImGui::Render()` (closing the frame that the `UI`/`DebugMenu` systems built with `ImGui::NewFrame` during the tick), copies all draw lists into the frame's buffers (growing them as needed). Nothing is drawn when the draw data is empty.

**record()** (line 135): binds the pipeline, font set, buffers, sets the viewport to the ImGui display size, pushes scale/translate, and issues one scissored indexed draw per ImGui command (binding a texture set when a command has a `TextureId`, e.g. ImPlot), then restores the full scissor. The pass touches no component or context variable of the registry.

## Lifecycle

### `update`

Main thread: ImGui::Render() and copy of the draw lists into the frame's buffers (line 104).

### `record`

Desktop target only; scissored indexed draws (line 135). Runs on the desktop recording worker.

### `construct`

ImGui context, font atlas upload, per-frame buffers (src/renderer/passes/ui_pass.cpp:27).

### `createPipeline`

Desktop only, in the final render pass: `uirender.vert.glsl` + `uirender.frag.glsl`, alpha blending (line 80).

### `destroy`

Destroys Vulkan objects.

## Expected behaviour

- Never recorded for the headset target.
- Drawn last, over the final picture, after the sun composite.
- Each frame's ImGui frame is ended by this pass's update(): a scene without it never calls ImGui::Render().

## Ordering

Must be listed (rendered scenes include common/desktop.json, whose UI and DebugMenu systems build the ImGui frame during the tick). Its update runs in `Renderer::render` after the systems ticked. Scenes: every rendered scene (the same list as `model`).

## Components (read / write)

_None._

## Context variables (read / write)

_None._

## Side effects

- Global ImGui state (creates the context, ImGui::Render each frame)
- Font atlas GPU upload
- Writes per-frame host-visible buffers
- Records scissored indexed draws into the desktop command buffer (final render pass)

