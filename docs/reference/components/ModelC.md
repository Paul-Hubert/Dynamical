---
title: "ModelC"
kind: component
generated: tools/gen_reference.py
header: "src/renderer/model/model.h:21"
registered_as: ""
---
# ModelC

GPU mesh of a loaded glTF file (or code mesh), on its own entity; instances point at that entity with ModelRenderable.

| | |
|---|---|
| Kind | component |
| Header | [`src/renderer/model/model.h:21`](../../../src/renderer/model/model.h#L21) |

## Description

One vertex buffer (`ModelVertex`: position, normal, uv; 32 bytes) and one 32-bit index buffer with node transforms baked in, split into parts (index range + material). Buffers are created with `Context::rayInputUsage()` so they can be traced.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `vertices` | `std::shared_ptr<VmaBuffer>` | null | ModelVertex buffer |
| `indices` | `std::shared_ptr<VmaBuffer>` | null | uint32 indices |
| `parts` | `std::vector<Part>` | {} | first_index, index_count, material |
| `materials` | `std::vector<Material>` | {} | base_color (vec4, default 1), image (null: white), set (material descriptor set, made by pass:model) |
| `min / max` | `glm::vec3` | 0 | bounds in model space, metres |
| `ray_mesh` | `int32_t` | -1 | index in RayMeshes, given by pass:model with ray tracing |

## Lifecycle

Created on a new entity by ModelManager::load / add; material sets and ray_mesh filled by ModelPass::update; all ModelC are cleared by Renderer::finish before the device is destroyed.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [ModelLineup](../systems/ModelLineup.md), [renderer:RayScene](../systems/renderer_RayScene.md) |
| **W** write | [renderer:ModelManager](../systems/renderer_ModelManager.md), [renderer:Renderer](../systems/renderer_Renderer.md) |
| **RW** readwrite | [pass:model](../systems/pass_model.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [ModelLineup](../systems/ModelLineup.md) | system | Host | **R** | get | Bounds of each loaded model (on the model entity owned by ModelManager). |
| [pass:model](../systems/pass_model.md) | pass |  | **RW** | view, try_get | update writes materials[].set and ray_mesh; record reads buffers, parts, materials |
| [renderer:ModelManager](../systems/renderer_ModelManager.md) | renderer |  | **W** | create_entity, emplace | one entity per loaded file or code mesh |
| [renderer:RayScene](../systems/renderer_RayScene.md) | renderer |  | **R** | try_get | ray_mesh of the model |
| [renderer:Renderer](../systems/renderer_Renderer.md) | renderer |  | **W** | erase | finish(): reg.clear<ModelC>() releases the GPU buffers before the device |

## Side effects of those systems

### [ModelLineup](../systems/ModelLineup.md)

- Reads the `resources/models` directory and glTF files.
- Creates entities with dynamic Jolt bodies.
- GPU uploads of the models (ModelManager).

### [pass:model](../systems/pass_model.md)

- Vulkan descriptor set allocation and image views on the main thread
- One white texture upload at construction

### [renderer:ModelManager](../systems/renderer_ModelManager.md)

- Reads glTF/glb files and their images
- Creates entities
- GPU uploads
- Logs load errors

### [renderer:RayScene](../systems/renderer_RayScene.md)

- GPU acceleration structure builds and refits recorded in the compute command buffer each frame
- GPU memory allocations (scratch, structures, geometry table, instance buffers)
- Entt signal on ChunkTriangles destruction

### [renderer:Renderer](../systems/renderer_Renderer.md)

- Creates the SDL window, Vulkan instance/device, OpenXR session
- GPU submissions every frame (transfer, compute, one graphics submit), presents the swapchain, ends the OpenXR frame
- Taskflow: two recording tasks a frame
- Waits on fences (blocks when the GPU or the monitor is slower)
- Logs an error for unknown pass names

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/view/systems/base_scene.cpp:79`](../../../src/view/systems/base_scene.cpp#L79) | **R** | mesh bounds of a loaded model |

