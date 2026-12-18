---
title: "renderer:VRRender"
kind: renderer
generated: tools/gen_reference.py
class: "VRRender"
scope: ""
---
# renderer:VRRender

The headset render target: OpenXR session events and frame loop, one view set and ViewUBO per eye placed by the VRRig, records the passes for both eyes, owns VRActions.

| | |
|---|---|
| Kind | renderer |
| Class | `VRRender` |
| Needs renderer | yes |
| Sources | [`src/renderer/vr_render/vr_render.h:26`](../../../src/renderer/vr_render/vr_render.h#L26), [`src/renderer/vr_render/vr_render.cpp:22`](../../../src/renderer/vr_render/vr_render.cpp#L22), [`src/renderer/vr_render/vr_render.cpp:110`](../../../src/renderer/vr_render/vr_render.cpp#L110), [`src/renderer/vr_render/vr_render.cpp:217`](../../../src/renderer/vr_render/vr_render.cpp#L217) |

## Functionality

**Construction** (src/renderer/vr_render/vr_render.cpp:22): emplaces `VRRig` (kept if a system made it), creates `VRActions` (which emplaces `VRInput` even without a headset). Without OpenXR (`ctx.vr.enabled()` false) it stops there. Otherwise per frame a command buffer and per eye a view set + mapped `ViewUBO`; with ray tracing a `SunVisibility` with one image set per eye.

**pollEvents** (line 110): handles OpenXR session state changes (begin on READY, end on STOPPING, loss), writes `VRInput::focused` (state FOCUSED) and `VRInput::session_running`; logs session start/stop/loss.

**prepare(frame)** (line 161): when enabled, polls events; if the session runs, `xrWaitFrame` + `xrBeginFrame` and `VRActions::sync(predictedDisplayTime)` (head and controllers into `VRInput`).

**acquire / updateView** (lines 200, 217, main thread): acquires each eye's swapchain image, locates the views at the predicted display time, and for each eye `world_from_eye = VRRig::transform() * eye pose`, writes view-projection (near 0.05, far 3000), position + time, `treeShadeView`, inverse, previous matrices, `lightingView(reg, VR)` (RenderSettings::lighting[1]) and the view set.

**record** (line 257, worker): per eye, the scene passes (in the SunVisibility scene pass then trace + composite with ray tracing) into the eye's swapchain image; GPU zones `Headset`, `Headset eye N`. **endFrame** (line 328): releases the images and submits the projection layer with `xrEndFrame`, marks a `Headset` profiler frame.

## Lifecycle

### `record`

Worker thread, read only (line 257).

### `construct`

Emplaces VRRig, makes VRActions (emplaces VRInput); per-frame/eye resources when OpenXR is enabled.

### `prepare`

OpenXR events (writes VRInput::focused / session_running), wait/begin frame, VRActions::sync (line 161).

### `updateView`

Main thread: reads VRRig and RenderSettings, writes the eye UBOs and view sets (line 217).

### `endFrame`

xrEndFrame with the projection layer (line 328).

### `destroy`

Resets VRActions, requests session exit when running.

## Expected behaviour

- VRRig and VRInput exist in every rendered scene, even without a headset (VRInput::enabled false).
- VRInput::session_running mirrors the OpenXR session; focused only in the FOCUSED state.
- Nothing is recorded for the headset unless a frame was begun and the runtime asked to render.

## Ordering

Driven by `Renderer::prepare` (before the systems: the systems see this frame's VRInput) and `Renderer::render`.

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`VRRig`](../components/VRRig.md) | **RW** (readwrite) | emplace, get | emplaced at construction; transform() places the eyes in the world |
| [`VRInput`](../components/VRInput.md) | **RW** (readwrite) | get | pollEvents writes focused and session_running (VRActions writes the poses) |
| [`RenderSettings`](../components/RenderSettings.md) | **R** (read) | find | through treeShadeView and lightingView(VR) |

## Side effects

- OpenXR session begin/end, xrWaitFrame (blocks to the headset's pace), xrEndFrame
- Logs session events
- Profiler frame `Headset`
- Acquires, waits and releases the per-eye OpenXR swapchain images
- Records the headset command buffer (per eye) every rendered frame

## See also

- [docs/players.md](../../players.md)

