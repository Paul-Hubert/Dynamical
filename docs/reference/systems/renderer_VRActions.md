---
title: "renderer:VRActions"
kind: renderer
generated: tools/gen_reference.py
class: "VRActions"
scope: ""
---
# renderer:VRActions

OpenXR action set for the controllers (pose, trigger, grip, thumbstick, primary button, stick click) and the head; writes them each frame into the VRInput context variable in stage space.

| | |
|---|---|
| Kind | renderer |
| Class | `VRActions` |
| Needs renderer | yes |
| Sources | [`src/renderer/vr_render/vr_input.h:14`](../../../src/renderer/vr_render/vr_input.h#L14), [`src/renderer/vr_render/vr_input.cpp:20`](../../../src/renderer/vr_render/vr_input.cpp#L20), [`src/renderer/vr_render/vr_input.cpp:137`](../../../src/renderer/vr_render/vr_input.cpp#L137) |

## Functionality

Owned by `VRRender` (src/renderer/vr_render/vr_render.cpp:28). **Construction** (src/renderer/vr_render/vr_input.cpp:20) emplaces `VRInput` and sets `enabled = ctx.vr.enabled()`; with a runtime it creates the action set and actions, suggests bindings for the Oculus Touch, Valve Index and Khronos simple controller profiles, attaches the action set and creates the hand and view spaces.

**sync(time)** (line 137), called by `VRRender::prepare` after `xrWaitFrame`/`xrBeginFrame` with the predicted display time (returns at once without OpenXR): locates the view space (`VRInput::head`). When the session is not focused every hand is reset to defaults and it returns. Otherwise `xrSyncActions`, then per hand: trigger value and its rising edge over 0.8 (`trigger_pressed`), grip, thumbstick, primary button and its rising edge, stick click, and the grip pose with linear and angular velocities (stage space) or `pose.valid = false`.

## Lifecycle

### `construct`

Emplaces VRInput; OpenXR actions, bindings, spaces (src/renderer/vr_render/vr_input.cpp:20).

### `sync`

Each headset frame, from Renderer::prepare via VRRender::prepare: writes VRInput (line 137).

### `destroy`

Destroys spaces and the action set.

## Expected behaviour

- VRInput is written before the systems tick (Renderer::prepare), in stage space; systems move it to the world with VRRig.
- trigger_pressed / primary_pressed are true for one frame on the press.
- Without focus both hands are default (invalid poses, zero inputs).

## Ordering

Before every system of the frame (inside Renderer::prepare). Consumers: VRControl, VRPlayerInput, VRTracking, VRHands and the passes/helpers that place the headset eye.

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`VRInput`](../components/VRInput.md) | **RW** (readwrite) | emplace, get | head, hands[] (pose, velocities, trigger, grip, thumbstick, buttons and edges); reads focused and previous button states |

## Side effects

- OpenXR calls (xrSyncActions, xrLocateSpace)

## See also

- [docs/players.md](../../players.md)

