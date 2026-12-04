# src/renderer/context

The Vulkan and OpenXR context of the renderer: one `Context` object, a member of `Renderer`, published to the registry as the `Context*` context variable. It is built in a fixed order because OpenXR decides the Vulkan extensions and the physical device: `VRContext` -> `Windu` (SDL window) -> `Instance` -> `Device` (+ VMA, ray tracing support) -> `GpuProfile` -> `Transfer` -> `Compute` -> `Swapchain`. It also owns the layout of set 0 of every scene pipeline (the view set) and writes its shared bindings.

## Files

| File | What it is |
|---|---|
| [`context.h`](../../../../../../src/renderer/context/context.h), [`context.cpp`](../../../../../../src/renderer/context/context.cpp) | `Context`: the members above, `view_layout` (bindings 0-3, and 4-12 with ray tracing, the arrays partially bound), the handles the lighting objects publish for the view set, `writeViewSet()`, `viewPoolSizes()`, `sceneAttachments()` (1, or 2 with ray tracing), `sceneDepthFormat()` (D32S8 when sampled depth-stencil is supported, else D32 / D16), `rayInputUsage()`; emplaces `Context*` |
| [`vr_context.h`](../../../../../../src/renderer/context/vr_context.h), [`vr_context.cpp`](../../../../../../src/renderer/context/vr_context.cpp) | `VRContext`: OpenXR instance, system, session, stage reference space, one swapchain per eye. Disabled (desktop alone) when `Settings::vr_mode == 0`, or no runtime or headset is found |
| [`windu.h`](../../../../../../src/renderer/context/windu.h), [`windu.cpp`](../../../../../../src/renderer/context/windu.cpp) | `Windu`: the SDL2 window (size and fullscreen from `Settings`, hidden with `RunArgs::window_hidden`) and its Vulkan surface |
| [`instance.h`](../../../../../../src/renderer/context/instance.h), [`instance.cpp`](../../../../../../src/renderer/context/instance.cpp) | `Instance`: the Vulkan instance (extensions OpenXR and SDL ask for), debug messenger, `api_version` |
| [`device.h`](../../../../../../src/renderer/context/device.h), [`device.cpp`](../../../../../../src/renderer/context/device.cpp) | `Device`: physical device choice, logical device, graphics / compute / transfer queues and their families, VMA allocator, `sampler_anisotropy`, `ray` (`RayContext`, off with `RunArgs::ray_tracing = false`), `calibrated_timestamps` for the profiler |
| [`ray_context.h`](../../../../../../src/renderer/context/ray_context.h), [`ray_context.cpp`](../../../../../../src/renderer/context/ray_context.cpp) | `RayContext`: detects acceleration structures and ray queries, the extensions and features (Vulkan 1.2, buffer device address, descriptor indexing) the device is created with; `scratch_alignment` |
| [`transfer.h`](../../../../../../src/renderer/context/transfer.h), [`transfer.cpp`](../../../../../../src/renderer/context/transfer.cpp) | `Transfer`: upload command buffer of the frame and staging buffers; `createImage`, `createImageMips`, `createBuffer`, `updateImage` (part of an image that stays in its layout); `check()` frees finished uploads and marks their buffers and images ready |
| [`compute.h`](../../../../../../src/renderer/context/compute.h), [`compute.cpp`](../../../../../../src/renderer/context/compute.cpp) | `Compute`: a ring of `NUM_FRAMES` compute command buffers with fences; `getCommandBuffer()` marks the frame as having compute work, `ringIndex()` is the buffer being recorded (its previous use is done) |
| [`swapchain.h`](../../../../../../src/renderer/context/swapchain.h), [`swapchain.cpp`](../../../../../../src/renderer/context/swapchain.cpp) | `Swapchain`: the window's swapchain (B8G8R8A8 sRGB; FIFO, or mailbox / immediate with a headset or `gpu_times`), `acquire`, `present`, `findSupportedFormat`, `readable` (transfer source for captures) |
| [`gpu_profile.h`](../../../../../../src/renderer/context/gpu_profile.h), [`gpu_profile.cpp`](../../../../../../src/renderer/context/gpu_profile.cpp) | `GpuProfile`: the Tracy Vulkan context; `DY_GPU_ZONE`, `DY_GPU_ZONE_DYNAMIC`; `beginFrame()`, `collect()`. Nothing without `profile=true` |
| [`num_frames.h`](../../../../../../src/renderer/context/num_frames.h) | `NUM_FRAMES = 3`, frames in flight |
| [`loader.inl`](../../../../../../src/renderer/context/loader.inl) | `INST_LOAD` / `DEV_LOAD` macros to fetch extension function pointers |

## ECS access

- Creates the [Context*](../../../../components/Context.md) context variable (constructor).
- Reads `Settings` (`vr_mode`, `window_width`, `window_height`, `fullscreen`) with `get`: the context needs it to exist.
- Reads `RunArgs` with `find` (`window_hidden`, `gpu_times`, `ray_tracing`).
- Nothing else: the context does not touch components.

## The view set

`writeViewSet(set, frame, first)` writes bindings 1 to 12 of a set of `view_layout` from the handles the lighting objects keep in the context: `tree_shade_view` (re-written every call, the image is replaced when plants change), `soil_view` and `lights_buffers[frame]` (first call only), `tlas` and `ray_geometries` (every call, they are replaced when they grow), and only the new elements of `ray_textures`, `probe_light` / `probe_direct` and `plant_volumes`, tracked per set. Binding 0 (the `ViewUBO`) is written by whoever made the set. A set must only be written when its frame's fence was waited for.

## Systems and components

None defined here beyond `Context*`. Systems that record GPU work get the context with `reg.ctx().get<Context*>()`: [Terrain](../../../../systems/Terrain.md) and `InputSys` (`src/view/systems/input.cpp`).

## Around it

Parent: [src/renderer](../README.md). The render targets ([classic_render](../classic_render/README.md), [vr_render](../vr_render/README.md)) use the swapchain and the OpenXR swapchains; every pass uses `Transfer` for uploads and `view_layout` as set 0. Docs: [lighting](../../../../../lighting.md) (ray tracing support), [profiling](../../../../../profiling.md) (`GpuProfile`).
