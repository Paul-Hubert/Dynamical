---
title: "src/renderer/vr_render"
kind: folder
generated: tools/gen_reference.py
---
# `src/renderer/vr_render/`

The OpenXR headset render target and its controller input: session events, frame loop, per-eye views placed by VRRig, VRActions writing VRInput.

## How it fits together

`VRRender` (created by Renderer) emplaces `VRRig` and owns `VRActions`, which emplaces `VRInput`. `Renderer::prepare` -> `VRRender::prepare` polls events (VRInput::focused/session_running), waits and begins the XR frame and calls `VRActions::sync` (head and hands into VRInput) before the systems tick. `render()` -> `acquire`, `updateView` (per eye ViewUBO from VRRig x eye pose), `record` (worker thread), `endFrame`. Without a runtime or with vr_mode 0 only VRRig and VRInput exist.

## Files

| File | Role |
|---|---|
| [`renderpass.cpp`](../../../src/renderer/vr_render/renderpass.cpp) | VRRenderpass: render pass, depth buffers and framebuffers per eye and swapchain image |
| [`renderpass.h`](../../../src/renderer/vr_render/renderpass.h) | VRRenderpass declaration |
| [`vr_input.cpp`](../../../src/renderer/vr_render/vr_input.cpp) | VRActions: OpenXR action set, bindings for Touch/Index/simple controllers, sync() writes VRInput (head, hands, buttons, velocities) |
| [`vr_input.h`](../../../src/renderer/vr_render/vr_input.h) | VRActions declaration |
| [`vr_render.cpp`](../../../src/renderer/vr_render/vr_render.cpp) | VRRender: session events, xrWaitFrame/BeginFrame/EndFrame, per-eye view UBOs and recording, SunVisibility per eye |
| [`vr_render.h`](../../../src/renderer/vr_render/vr_render.h) | VRRender declaration |

## Systems implemented here

- [renderer:VRActions](../systems/renderer_VRActions.md): OpenXR action set for the controllers (pose, trigger, grip, thumbstick, primary button, stick click) and the head; writes them each frame into the VRInput context variable in stage space.
- [renderer:VRRender](../systems/renderer_VRRender.md): The headset render target: OpenXR session events and frame loop, one view set and ViewUBO per eye placed by the VRRig, records the passes for both eyes, owns VRActions.

