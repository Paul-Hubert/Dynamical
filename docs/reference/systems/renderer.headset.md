# renderer.headset

| | |
|---|---|
| Class | `dy::VRRender` (`src/renderer/vr_render/vr_render.h`, `vr_render.cpp`), `dy::VRActions` (`src/renderer/vr_render/vr_input.h`, `vr_input.cpp`), render pass in `vr_render/renderpass.*` |
| Registered | not a system: owned by `Renderer` — scope Pass |
| Params | `vr_mode` setting (0 desktop only, 1 headset alongside when a runtime is found) |
| Runs | `prepare()` in `Renderer::prepare` (before the systems: `VRInput` is fresh for `VRControl`, `VRTracking`, ...); `acquire()` and `updateView()` in `Renderer::render`; `record()` on a taskflow worker; `endFrame()` after the graphics submit |

## Purpose

The headset render target over OpenXR: session state, frame loop, controller actions into the `VRInput` context
variable, one swapchain, view UBO and view set per eye, recording of the scene passes per eye.

## Behaviour

**Constructor**: emplaces `VRRig`; creates `VRActions`, which emplaces `VRInput` (`enabled = ctx.vr.enabled()`) even
without a headset. With VR: action set `gameplay` with actions hand pose, trigger, grip, thumbstick, primary button,
thumbstick click on both hands; suggested bindings for the Oculus Touch, Valve Index and KHR simple profiles
(rejections ignored); hand action spaces and a view space; attaches the action set. Per frame slot a command buffer
and per eye a view set and mapped `ViewUBO`. With ray tracing a `SunVisibility` with an extent per eye.

**prepare** (when enabled)
1. `pollEvents`: session READY → `xrBeginSession` (logs `VR session started`); STOPPING → `xrEndSession`; EXITING /
   LOSS_PENDING → not running (warning `VR session lost`, the desktop goes on); instance loss pending → not running.
   Writes `VRInput::focused` (state FOCUSED) on each state change and `VRInput::session_running` every frame.
2. When running: `xrWaitFrame` (blocks until the runtime wants a frame), `xrBeginFrame`, `should_render` from the frame
   state, then `VRActions::sync(predictedDisplayTime)`.

**VRActions::sync**: locates the view space in the stage space → `VRInput::head`. When not focused resets both hands.
Otherwise `xrSyncActions` and per hand: `trigger` (and `trigger_pressed` on crossing 0.8), `grip`, `thumbstick`,
`primary` (and `primary_pressed` on its rising edge), `thumbstick_click`, the grip pose with linear and angular
velocity (`pose.valid` false when it cannot be located).

**acquire / updateView** (when active): acquires and waits every eye's swapchain image; `xrLocateViews` at the predicted
display time; per eye `world_from_eye = VRRig::transform() * pose`, view projection from the eye's FOV (near 0.05,
far 3000, Vulkan clip space), position, `tree_shade`, `lighting` (`lightingView(VR)`), previous view projection and
position of that eye; `writeViewSet`.

**record**: GPU zone `Headset`, then per eye (`Headset eye 0/1`): with ray tracing the scene in `SunVisibility`, the
rays and the composite into the eye's swapchain image; without, the scene passes directly. Zones `<pass> (headset)`.

**endFrame**: releases the images and calls `xrEndFrame` with a projection layer when something was rendered, an empty
frame otherwise.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `VRRig` | context | RW | emplace; get (`transform()`) |
| `VRInput` | context | RW | emplace (VRActions); get, written by `pollEvents` and `sync` |
| `RenderSettings` | context | R | find (through `treeShadeView`, `lightingView`) |

## Side effects

- OpenXR session and frame calls; blocks in `xrWaitFrame`; logs session state changes.

## Interactions

- `VRControl`, `VRTracking`, `VRHands`, `VRPlayerInput` and others read `VRInput` after `prepare`; `VRControl`,
  `VRBody`, `DesktopView` write `VRRig` before `render`.
- `renderer.lights`, `renderer.ray_scene`, `renderer.probes`, the vegetation and animal passes use the head position
  (through `VRRig` and `VRInput`) as a second viewer.

## Tests and scenes

Not run in a headset by the tests; `player_vr.capture.json` runs the scene on the desktop.
