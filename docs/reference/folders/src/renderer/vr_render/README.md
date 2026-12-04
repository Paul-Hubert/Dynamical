# src/renderer/vr_render

The headset render target, recorded every frame next to the desktop one (it never replaces it), and the OpenXR actions that fill the `VRInput` context variable.

## Files

| File | What it is |
|---|---|
| [`vr_render.h`](../../../../../../src/renderer/vr_render/vr_render.h), [`vr_render.cpp`](../../../../../../src/renderer/vr_render/vr_render.cpp) | `VRRender`: emplaces `VRRig`; creates `VRActions` (even with VR off); `prepare()` polls OpenXR events, `xrWaitFrame`, `xrBeginFrame`, `VRActions::sync`; `acquire()` the eye images; `updateView()` locates the views and writes one `ViewUBO` per eye (`VRRig::transform() x eye pose`, Vulkan clip-space projection from the asymmetric field of view, near 0.05, far 3000); `record()` the passes once per eye; `endFrame()` releases the images and submits a projection layer |
| [`renderpass.h`](../../../../../../src/renderer/vr_render/renderpass.h), [`renderpass.cpp`](../../../../../../src/renderer/vr_render/renderpass.cpp) | `VRRenderpass`: render pass of the eye swapchains, one framebuffer and depth buffer per eye and swapchain image |
| [`vr_input.h`](../../../../../../src/renderer/vr_render/vr_input.h), [`vr_input.cpp`](../../../../../../src/renderer/vr_render/vr_input.cpp) | `VRActions`: OpenXR action set "gameplay" (hand pose, trigger, grip, thumbstick, primary button, thumbstick click), bindings for Oculus Touch, Valve Index, KHR simple controller; `sync()` writes `VRInput` |

## How `VRInput` is written

`VRInput` (`src/logic/components/vr.h`) is the raw state of the headset, in OpenXR stage space. Two objects here write it, both on the main thread inside `Renderer::prepare()`, before the systems tick:

- **`VRActions` constructor** (inside the `VRRender` constructor, so always, VR on or off): `reg.ctx().emplace<VRInput>()`, `enabled = ctx.vr.enabled()`.
- **`VRRender::pollEvents()`** (every `prepare()` when VR is enabled): on each session state change, `focused = (state == XR_SESSION_STATE_FOCUSED)`; at the end, `session_running` = whether the session was begun and not stopped, lost or exiting.
- **`VRActions::sync(predictedDisplayTime)`** (after `xrBeginFrame`, only when the session runs and VR is enabled):
  - `head` = pose of the view space at the predicted display time (`valid` only if position and orientation are valid); left as it was when it cannot be located.
  - When `focused` is false, each `hands[i]` is reset to `Hand{}` and nothing else is read.
  - Otherwise, per hand (`left = 0`, `right = 1`): `trigger` (0 when the action is inactive), `trigger_pressed` = trigger crossed 0.8 upward since last frame, `grip`, `thumbstick`, `primary` and `primary_pressed` (rising edge), `thumbstick_click`, `pose` + `linear_velocity` + `angular_velocity` from the hand's grip space (velocities zero where not valid; `pose.valid = false` when the space cannot be located).

Readers in the renderer: `Lights`, `RayScene`, `ProbeVolume`, `VegetationPass`, `AnimalPass` (head position as a viewer, when `session_running`). Readers outside (files that use it): `src/view/systems/vr_control.cpp`, `debug_menu.cpp`, `src/view/player_input.cpp`, `roller_player.cpp`, `src/logic/systems/chunk_systems.cpp` (streaming around the head), `src/logic/player/vr_player.cpp`, `grab.cpp`, `player_body.cpp`.

## ECS access

| What | Access | Who | Note |
|---|---|---|---|
| `VRRig` (context) | create, read | `VRRender` | emplaced in the constructor; `transform()` in `updateView` |
| `VRInput` (context) | create, readwrite | `VRActions` | as above |
| `VRInput` (context) | readwrite | `VRRender` | `focused`, `session_running` |
| `RenderSettings` (context) | read | `VRRender` | `treeShadeView()`, `lightingView(VR)` |

## Recording

GPU zone "Headset", then per eye "Headset eye N": with ray tracing the scene in `SunVisibility`'s pass, sun rays ("Sun rays (headset)"), then the eye's render pass with the composite ("Composite (headset)"); without, the passes straight into the eye's render pass; overlays last (none support VR today). The VR command buffer goes in the same graphics submit as the desktop one. `VRRender::active()` is false (nothing recorded) unless a frame was begun and the runtime set `shouldRender`.

## Around it

Parent: [src/renderer](../README.md). OpenXR setup in [context](../context/README.md) (`VRContext`). Docs: [players](../../../../../players.md) (VR players read `VRInput`).
