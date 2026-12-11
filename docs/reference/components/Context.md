---
title: "Context"
kind: context
generated: tools/gen_reference.py
header: "src/renderer/context/context.h:25"
registered_as: ""
---
# Context

The renderer's Vulkan/OpenXR/SDL context, stored in the registry context as a raw pointer `Context*`.

| | |
|---|---|
| Kind | context |
| Header | [`src/renderer/context/context.h:25`](../../../src/renderer/context/context.h#L25) |

## Description

Stored as `reg.ctx().emplace<Context*>(this)` by its constructor (src/renderer/context/context.cpp:7); the object itself is a member of `Renderer`. Systems that need the GPU (`Terrain`, `ModelManager`, `loadGLTF`, `Input`) fetch `*reg.ctx().get<Context*>()`. It holds, in construction order, `VRContext vr` (OpenXR instance, session, swapchains), `Windu win` (SDL window and surface), `Instance`, `Device device` (+ VMA, `RayContext ray`), `GpuProfile`, `Transfer transfer` (staging uploads, `updateImage`), `Compute compute` (the frame's compute command buffer ring) and `Swapchain swap`, plus the shared descriptor layout of set 0 (`view_layout`) and the handles its owners publish for `writeViewSet`: tree shade view/sampler (binding 1), soil view/sampler (2), lights buffers (3), with ray tracing the TLAS (4), geometry table (5), ray textures (6, up to 512), probe index (7), probe pages (8, 9, up to 16) and plant volumes (10-12, up to 128). `frame_index` is the frame in flight (0..NUM_FRAMES-1).

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `vr` | `VRContext` |  | OpenXR instance/session/swapchains; enabled() false without a runtime or with vr_mode 0 |
| `win` | `Windu` |  | SDL window and Vulkan surface |
| `instance` | `Instance` |  | Vulkan instance |
| `device` | `Device` |  | logical/physical device, queues (g_i), VMA, ray (RayContext), sampler_anisotropy |
| `gpu_profile` | `GpuProfile` |  | Tracy Vulkan context (profile=true) |
| `transfer` | `Transfer` |  | upload queue: createBuffer/createImage/updateImage, flushed in Renderer::render |
| `compute` | `Compute` |  | compute command buffer of the frame (marching cubes, rays, probes) |
| `swap` | `Swapchain` |  | desktop swapchain |
| `view_layout` | `vk::DescriptorSetLayout` |  | set 0 of every scene pipeline (bindings 0-3, 4-12 with ray tracing) |
| `tree_shade_view / tree_shade_sampler` | `vk::ImageView / vk::Sampler` | null | binding 1, set by TreeShade |
| `soil_view / soil_sampler` | `vk::ImageView / vk::Sampler` | null | binding 2, set by SoilMaps |
| `lights_buffers` | `std::array<vk::Buffer, NUM_FRAMES>` | {} | binding 3, set by Lights |
| `tlas` | `vk::AccelerationStructureKHR` | null | binding 4, RayScene's top level |
| `ray_geometries` | `vk::Buffer` | null | binding 5, RayScene's geometry table |
| `ray_textures` | `const std::vector<vk::DescriptorImageInfo>*` | nullptr | binding 6, RayMeshes::textures |
| `probe_index_view / probe_index_sampler / probe_light / probe_direct` | `views and pointers` | null | bindings 7-9, ProbeVolume |
| `plant_volumes` | `const std::array<std::vector<vk::DescriptorImageInfo>, 3>*` | nullptr | bindings 10-12, PlantVolumes |
| `frame_index` | `uint32_t` | 0 | frame in flight, advanced by Renderer::prepare |

## Lifecycle

Built by the Renderer constructor before any system exists; the pointer stays valid until the Renderer is destroyed after the systems (src/view/game.cpp). Never present in headless (dynamical_train) runs.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [Input](../systems/Input.md), [Terrain](../systems/Terrain.md), [renderer:ModelManager](../systems/renderer_ModelManager.md) |
| **W** write | [renderer:Renderer](../systems/renderer_Renderer.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Input](../systems/Input.md) | system | Host | **R** | get | `Context*` context variable: `ctx.win` for `SDL_GetWindowSize`. |
| [Terrain](../systems/Terrain.md) | system | Host | **R** | get | `Context*`: device, compute command buffer and ring, GPU profiler |
| [renderer:ModelManager](../systems/renderer_ModelManager.md) | renderer |  | **R** | get | transfer queue for the buffer/texture uploads (add, loadGLTF) |
| [renderer:Renderer](../systems/renderer_Renderer.md) | renderer |  | **W** | emplace | pointer to the renderer's Context, emplaced by the Context constructor |

## Side effects of those systems

### [Input](../systems/Input.md)

- Drains the process-wide SDL event queue (`SDL_PollEvent`); no other system sees SDL events afterwards.
- Reads the OS mouse state (`SDL_GetMouseState`).

### [Terrain](../systems/Terrain.md)

- GPU allocations (VMA) and Vulkan pipeline/descriptor creation
- Records compute dispatches, buffer updates and copies into the frame's compute command buffer
- Reads `./resources/mclookup.bin` and `./resources/shaders/marchingcubes.comp.glsl.spv`
- Destroys chunk entities
- Logs `Terrain : out of chunk slots`
- Tracy zone `Mesh chunks`, GPU zone `Marching cubes`, plot `Chunks meshed`

### [renderer:ModelManager](../systems/renderer_ModelManager.md)

- Reads glTF/glb files and their images
- Creates entities
- GPU uploads
- Logs load errors

### [renderer:Renderer](../systems/renderer_Renderer.md)

- Creates the SDL window, Vulkan instance/device, OpenXR session
- GPU submissions every frame (transfer, compute, one graphics submit), presents the swapchain, ends the OpenXR frame
- Taskflow: two recording tasks a frame
- Waits on fences (blocks when the GPU or the monitor is slower)
- Logs an error for unknown pass names

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/renderer/model/gltf_loader.cpp:127`](../../../src/renderer/model/gltf_loader.cpp#L127) | **R** | uploads model buffers and textures |
| [`src/renderer/model/model_manager.cpp:41`](../../../src/renderer/model/model_manager.cpp#L41) | **R** | uploads code-built meshes |

