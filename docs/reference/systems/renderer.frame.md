# renderer.frame

| | |
|---|---|
| Class | `dy::Renderer` (`src/renderer/renderer.h`, `src/renderer/renderer.cpp`) |
| Registered | not a system: created by `Game` (`src/view/game.cpp`) from the scene's `renderer` section (`RendererDef`: `passes`, `vr`) — scope Pass |
| Params | `RendererDef::passes` (list of `"terrain"`, `"grass"`, `"vegetation"`, `"animals"`, `"model"`, `"ui"`, in draw order); command line `lighting=off|low|medium|high`, `probe_rays=<n>`, `far_plants=volumes|rays|screen|none`, `graphics=<preset>` |
| Runs | `prepare()` at the top of the main loop, before `pre_tick`; `render()` after `post_tick` (and the probe sample); `preinit()` before the systems' preinit, `init()` after their init; `finish()` in `~Game` after the systems' finish |

## Purpose

The frame of the renderer: owns the Vulkan / OpenXR `Context`, the lighting stages (`Lights`, and with ray tracing
`RayScene`, `ProbeVolume`, `PlantVolumes`), `TreeShade`, `SoilMaps`, the two render targets (`ClassicRender` desktop,
`VRRender` headset) and the scene passes, and orders their CPU updates, GPU submissions and parallel recording.

## Behaviour

**Constructor**
1. Builds `Context` (in order `VRContext` → `Windu` → `Instance` → `Device` → `GpuProfile` → `Transfer` → `Compute` →
   `Swapchain`; it emplaces `Context*` in the registry context, starts the OpenXR session and creates the view set layout).
   `VRContext` reads `Settings::vr_mode`, `Windu` reads `Settings` window size and fullscreen and `RunArgs::window_hidden`,
   `Device` reads `RunArgs::ray_tracing`, `Swapchain` reads `RunArgs::gpu_times` (unthrottled present mode).
2. Per frame slot (`NUM_FRAMES` = 3): a signalled fence, a transfer semaphore, a compute semaphore.
3. Emplaces `ModelManager` and `RenderSettings` (code defaults); applies the current `Graphics` preset
   (`applyGraphicsPreset`) when the context has one; then `RunArgs`: `lighting` sets every target's tier,
   `probe_rays >= 0` sets `probe_rays_per_frame`, `far_plants` sets `far_plants_in_rays` (volumes or rays) and
   `far_plants_on_screen` (volumes or screen).
4. Creates `Lights`; with `ctx.device.ray.enabled()` also `RayScene`, `ProbeVolume`, `PlantVolumes`; then `TreeShade`,
   `SoilMaps`, `ClassicRender`, `VRRender` (which emplaces `VRRig` and `VRInput`).
5. Passes: `SkyPass` first always, then one per name of `desc.passes` (unknown names log an error). For each pass and
   each supported target (headset only when VR is enabled) a pipeline in the target's scene render pass, or its final
   render pass for overlays.

**init**: flushes the startup uploads (`ctx.transfer.flush`), waits for the device to be idle, checks the transfer.

**prepare** (before the systems tick)
1. `frame_index = (frame_index + 1) % NUM_FRAMES`; waits for that slot's fence (the GPU is done with it: its command
   buffers, UBOs, staging and read-backs may be reused; `Terrain` reads triangle counts on this basis).
2. `ClassicRender::prepare` (acquires the window image unless the window is hidden), `VRRender::prepare` (polls XR
   events, `xrWaitFrame` / `xrBeginFrame`, syncs the controller actions into `VRInput`).

**render** (after the systems tick)
1. `time` = seconds since construction, or `FrameClock::time` when `RunArgs::deterministic()`.
2. `ctx.transfer.check()`, `gpu_profile.beginFrame()`.
3. Main-thread updates in this order: `Lights::update(frame, time)`, `TreeShade::update`, `SoilMaps::update`, every
   pass's `update(frame)` in draw order, `PlantVolumes::prepare`, `RayScene::update`, `ProbeVolume::update(time)`,
   `PlantVolumes::update(probe view set)`. The order matters: the passes add meshes and `RayAnimals` before the ray
   scene reads them; the plant volume asks for its bake mesh before the scene is built and records its bake after.
4. Submits the transfer commands (signal the transfer semaphore) when not empty, then the compute commands (marching
   cubes, structures, probes, skinning, volumes) waiting on it when not empty.
5. Desktop `updateView` when it acquired an image; headset `acquire` + `updateView` when it renders.
6. Records the two command buffers concurrently on the `tf::Executor` (one task each) and waits. `record()` of the
   passes only reads shared state.
7. One graphics submit with both command buffers, waiting on the compute (or transfer) semaphore and the desktop
   acquire semaphore, signalling the desktop present semaphore and the slot's fence.
8. `VRRender::endFrame` (releases the eye images, `xrEndFrame`, also when nothing was drawn), `ClassicRender::present`.

**requestCapture / takeCapture**: the desktop copies its image to a host buffer at the end of its recording;
`takeCapture` waits for the fence and converts it to RGB.

**finish**: waits for the device; clears the `ModelC` storage and erases `ModelManager` (their GPU buffers must go
before the device). The destructor destroys passes, targets, lighting stages, then fences and semaphores.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Context` | context | W | emplace (`Context*`) |
| `ModelManager` | context | W | emplace, erase |
| `RenderSettings` | context | W | emplace, preset and command line applied |
| `Graphics` | context | R | find |
| `RunArgs` | context | R | find |
| `Settings` | context | R | get (VRContext, Windu) |
| `FrameClock` | context | R | get (deterministic time) |
| `Executor` | context | R | get (`tf::Executor`) |
| `ModelC` | component | W | `reg.clear<ModelC>()` in finish |

The stages it calls document their own accesses: `renderer.lights`, `renderer.tree_shade`, `renderer.soil_maps`,
`renderer.ray_scene`, `renderer.probes`, `renderer.plant_volumes`, `renderer.desktop`, `renderer.headset` (VR actions
writing `VRInput`), and the `pass.*` docs.

## Side effects

- Creates the SDL window, Vulkan instance and device, the OpenXR instance and session.
- One graphics, at most one transfer and one compute submission per frame; present; `xrEndFrame`.
- Blocks on the frame fence, on the monitor (FIFO present) and on `xrWaitFrame`.
- Taskflow tasks: the two recordings.
- Logs an error for an unknown pass name.

## Interactions

- Systems that record GPU work (`Terrain`) do so between `prepare` and `render`, into `ctx.compute`.
- Systems read `VRInput` updated by `prepare` in the same frame, and write `Camera` / `VRRig` read by `render`.
- `Capture` (`src/view/capture.h`) calls `requestCapture` / `takeCapture` around `render`.

## Tests and scenes

All captures in `tests/capture/` (goldens use `ray_tracing=false`); `GRAPHICS.*` (`tests/unit/graphics.cpp`) for the
presets it applies.
