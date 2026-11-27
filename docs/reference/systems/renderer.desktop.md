# renderer.desktop

| | |
|---|---|
| Class | `dy::ClassicRender` (`src/renderer/classic_render/classic_render.h`, `src/renderer/classic_render/classic_render.cpp`, render pass in `classic_render/renderpass.*`) |
| Registered | not a system: owned by `Renderer` — scope Pass |
| Params | `gpu_times=true` (RunArgs): time the passes |
| Runs | `prepare()` in `Renderer::prepare`; `updateView()` in `Renderer::render` before recording; `record()` on a taskflow worker in parallel with the headset; `present()` after the graphics submit |

## Purpose

The desktop window render target: swapchain image acquisition, one command buffer, view UBO and view descriptor set per
frame slot, recording of the scene passes and overlays, captures, optional per-pass GPU timings.

## Behaviour

- Constructor: render pass and framebuffers of the swapchain (`ClRenderpass`, colour + scene depth format), a command
  buffer, a view set (`ctx.writeViewSet(first = true)`) and a mapped `ViewUBO` buffer per slot, acquire semaphores, one
  present semaphore per swapchain image. With `gpu_times` a timestamp query pool (warning when the queue has no
  timestamps). With ray tracing a `SunVisibility` for the window extent; `getRenderpass()` is then its scene pass.
- `prepare`: reads the previous timings of the slot; when `Input::window_showing` is false acquires nothing
  (`active()` false), else acquires the next swapchain image.
- `updateView`: from the `Camera` context variable (`get`: must exist): `view_projection`, position + time,
  `tree_shade` (`treeShadeView`), inverse, the previous frame's view projection and position (for the sun resolve),
  `lighting` (`lightingView(Desktop)`); `SunVisibility::beginFrame`; `writeViewSet(first = false)` rewrites the bindings
  that change (tree shade map, TLAS, geometry table, new ray textures, probe pages, plant volumes).
- `record`: begins the buffer, collects GPU profiler queries, GPU zone `Desktop`. With ray tracing: the scene passes in
  the `SunVisibility` pass, `trace` (GPU zone `Sun rays (desktop)`), then the final pass with `composite`; without:
  the scene passes in the final pass. Overlays (UI) last. Each pass in a CPU zone `record <pass> (desktop)` and a GPU
  zone `<pass> (desktop)`, timestamps after each when timing. A requested capture copies the image to a host buffer.
- `present`: presents the acquired image (blocks on the monitor with FIFO).
- Timings: means per pass logged every 300 frames and at captures (`GPU ms over N frames (W x H) : ...`).

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Input` | context | R | find (`window_showing`) |
| `Camera` | context | R | get |
| `RenderSettings` | context | R | find (through `treeShadeView`, `lightingView`) |
| `RunArgs` | context | R | find (`gpu_times`) |

## Side effects

- Swapchain acquire / present; host read-back of captures; timestamp queries; logs of the timings.

## Interactions

- `Camera` is written by `PlayerControl`, `CameraWalk`, `DesktopView`, `FixedCamera`, captures.
- `renderer.frame` submits its command buffer with the headset's.

## Tests and scenes

All captures (`tests/capture/`), `grass_times.capture.json` with `gpu_times`.
