# src/renderer/vr_render

The headset render target over OpenXR, alongside the desktop: session events, frame loop, controller actions, one
swapchain, view UBO and view set per eye.

## Files

| File | What |
|---|---|
| `vr_render.h`, `vr_render.cpp` | `VRRender`: emplaces `VRRig`; `pollEvents` (session state into `VRInput`), `prepare` (`xrWaitFrame`, `xrBeginFrame`, action sync), `acquire`, `updateView` (eye poses, FOV projection, `VRRig` transform), `record` per eye (with `SunVisibility` under ray tracing), `endFrame` |
| `vr_input.h`, `vr_input.cpp` | `VRActions`: emplaces `VRInput`; action set `gameplay` (hand pose, trigger, grip, thumbstick, primary, thumbstick click) for Touch, Index and simple controllers; `sync` writes head and hands |
| `renderpass.h`, `renderpass.cpp` | `VRRenderpass`: render pass of the eye swapchains, a framebuffer and depth image per eye and swapchain image |

## Notes

`VRInput` and `VRRig` are defined in `src/logic/components/vr.h`; this folder creates and writes them.

## Docs

[renderer.headset](../systems/renderer.headset.md)
