---
title: "src/renderer/context"
kind: folder
generated: tools/gen_reference.py
---
# `src/renderer/context/`

The GPU and windowing context: OpenXR first (it chooses extensions and GPU), SDL window, Vulkan instance and device (+ VMA, ray query support), transfer and compute queues, swapchain, GPU profiler; gathered in `Context`, published as the `Context*` context variable.

## How it fits together

`Context` (context.h) constructs its members in order VRContext -> Windu -> Instance -> Device -> GpuProfile -> Transfer -> Compute -> Swapchain, then the set-0 descriptor layout and `writeViewSet` used by every target and compute pass. Registry use: `Context*` emplaced; `Settings` (vr_mode, window size, fullscreen) read by VRContext and Windu; `RunArgs` (ray_tracing, window_hidden, gpu_times) by Device, Windu and Swapchain. `Transfer` batches staging uploads flushed by Renderer::render; `Compute` provides the frame's compute command buffer (ring of NUM_FRAMES).

## Files

| File | Role |
|---|---|
| [`compute.cpp`](../../../src/renderer/context/compute.cpp) | Compute: ring of compute command buffers, flush with semaphores |
| [`compute.h`](../../../src/renderer/context/compute.h) | Compute declaration |
| [`context.cpp`](../../../src/renderer/context/context.cpp) | Context construction (emplaces Context*), view set layout, sceneDepthFormat, viewPoolSizes, writeViewSet |
| [`context.h`](../../../src/renderer/context/context.h) | Context declaration: members and the handles of set 0 published by their owners |
| [`device.cpp`](../../../src/renderer/context/device.cpp) | Device: physical device choice (from OpenXR), queues, features, ray tracing detection (RunArgs::ray_tracing), calibrated timestamps, VMA |
| [`device.h`](../../../src/renderer/context/device.h) | Device declaration |
| [`gpu_profile.cpp`](../../../src/renderer/context/gpu_profile.cpp) | GpuProfile: Tracy Vulkan context, collect |
| [`gpu_profile.h`](../../../src/renderer/context/gpu_profile.h) | GpuProfile and DY_GPU_ZONE macros |
| [`instance.cpp`](../../../src/renderer/context/instance.cpp) | Vulkan instance (extensions from SDL and OpenXR, validation layers, debug messenger) |
| [`instance.h`](../../../src/renderer/context/instance.h) | Instance declaration |
| [`loader.inl`](../../../src/renderer/context/loader.inl) | macros loading instance/device function pointers |
| [`num_frames.h`](../../../src/renderer/context/num_frames.h) | NUM_FRAMES = 3 frames in flight |
| [`ray_context.cpp`](../../../src/renderer/context/ray_context.cpp) | RayContext: detects acceleration structures and ray queries, extensions and features |
| [`ray_context.h`](../../../src/renderer/context/ray_context.h) | RayContext declaration (enabled(), scratch alignment) |
| [`swapchain.cpp`](../../../src/renderer/context/swapchain.cpp) | Swapchain: format, present mode (unthrottled with VR or gpu_times), images, acquire/present |
| [`swapchain.h`](../../../src/renderer/context/swapchain.h) | Swapchain declaration |
| [`transfer.cpp`](../../../src/renderer/context/transfer.cpp) | Transfer: staging buffers, createBuffer/createImage/createImageMips/updateImage, flush |
| [`transfer.h`](../../../src/renderer/context/transfer.h) | Transfer declaration |
| [`vr_context.cpp`](../../../src/renderer/context/vr_context.cpp) | VRContext: OpenXR instance, system, Vulkan requirements, session, reference space, per-eye swapchains (Settings::vr_mode) |
| [`vr_context.h`](../../../src/renderer/context/vr_context.h) | VRContext declaration |
| [`windu.cpp`](../../../src/renderer/context/windu.cpp) | Windu: SDL window (Settings size/fullscreen, RunArgs::window_hidden) and Vulkan surface |
| [`windu.h`](../../../src/renderer/context/windu.h) | Windu declaration |

## Systems implemented here

- [renderer:Renderer](../systems/renderer_Renderer.md): Owns the Vulkan context, both render targets, the lighting helpers and the scene passes; prepare() waits and acquires, render() updates every helper and pass on the main thread, submits transfer -> compute -> graphics and records both targets in parallel.

## Components and context types defined here

- [`Context`](../components/Context.md) (context): The renderer's Vulkan/OpenXR/SDL context, stored in the registry context as a raw pointer `Context*`.

