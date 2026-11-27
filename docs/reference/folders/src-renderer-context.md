# src/renderer/context

The graphics context: OpenXR first (it picks the Vulkan extensions and the GPU), the SDL window, the Vulkan instance,
the device (with VMA and the ray tracing features where available), the GPU profiler, the transfer and compute
command streams and the swapchain. `Context` aggregates them, emplaces itself as `Context*` in the registry context,
creates the view set layout and writes the shared bindings of the view sets.

## Files

| File | What |
|---|---|
| `context.h`, `context.cpp` | `Context`: members in construction order, view set layout (bindings 0-3, 4-12 with ray tracing, partially bound arrays), `sceneAttachments`, `sceneDepthFormat` (D32S8 when sampled, else D32), `viewPoolSizes`, `writeViewSet` (tree shade every frame, soil and lights once, TLAS, geometry table, ray textures, probe pages, plant volumes as they grow), `rayInputUsage` |
| `vr_context.h`, `vr_context.cpp` | `VRContext`: OpenXR instance, system, session, reference space, per-eye swapchains; `vr_mode=0` or no runtime / headset disables it (logged) |
| `windu.h`, `windu.cpp` | `Windu`: SDL2 window (size, fullscreen from `Settings`, hidden with `RunArgs::window_hidden`) and its Vulkan surface |
| `instance.h`, `instance.cpp` | `Instance`: Vulkan instance with the extensions SDL and OpenXR need, validation layers in debug, present support query |
| `device.h`, `device.cpp` | `Device`: physical device choice (the one OpenXR asks for, else by score), logical device, the one graphics queue `g_i`, VMA allocator, subgroup check (warning), `RayContext::detect` with `RunArgs::ray_tracing`, calibrated timestamps for the profiler, sampler anisotropy flag |
| `ray_context.h`, `ray_context.cpp` | `RayContext`: acceleration structures and ray queries (Vulkan 1.2, buffer device address, descriptor indexing) where the GPU has them; `enabled()`, `scratch_alignment` |
| `gpu_profile.h`, `gpu_profile.cpp` | `GpuProfile`: Tracy Vulkan context, `DY_GPU_ZONE` / `DY_GPU_ZONE_DYNAMIC`, `beginFrame`, `collect`; nothing without `profile=true` |
| `transfer.h`, `transfer.cpp` | `Transfer`: staging uploads recorded into the current upload's command buffer (`createBuffer`, `createImage`, `createImageMips`, `updateImage`); `flush` submits it with a fence, `check` frees the staging buffers of uploads whose fence signalled; `isEmpty` |
| `compute.h`, `compute.cpp` | `Compute`: a ring of compute command buffers with fences, the current one always begun; `getCommandBuffer` marks it non-empty, `flush` submits it when not empty, moves to the next one and waits its fence; `ringIndex`, `ringSize` |
| `swapchain.h`, `swapchain.cpp` | `Swapchain`: surface format (B8G8R8A8 sRGB), present mode (FIFO, mailbox / immediate with a headset or `gpu_times`), extent, images, `acquire`, `present`, `findSupportedFormat` |
| `num_frames.h` | `NUM_FRAMES` = 3 frames in flight |
| `loader.inl` | `INST_LOAD` / `DEV_LOAD` macros to load extension functions |

## Main types and entry points

- `Context` (registry context variable `Context*`), `ctx.device.ray.enabled()`, `ctx.transfer`, `ctx.compute`,
  `ctx.gpu_profile`, `ctx.frame_index`.

## Components and context variables defined here

- `Context` (context, as `Context*`).

## Docs

[renderer.frame](../systems/renderer.frame.md) (the Context is built by the Renderer).
