---
title: "pass:model"
kind: pass
generated: tools/gen_reference.py
class: "ModelPass"
scope: ""
---
# pass:model

Draws every Transform + ModelRenderable entity with the glTF mesh (ModelC) of the entity it points to; gives each new model its material sets and, with ray tracing, a RayMesh.

| | |
|---|---|
| Kind | pass |
| Class | `ModelPass` |
| Needs renderer | yes |
| Sources | [`src/renderer/passes/model_pass.h:17`](../../../src/renderer/passes/model_pass.h#L17), [`src/renderer/passes/model_pass.cpp:22`](../../../src/renderer/passes/model_pass.cpp#L22), [`src/renderer/passes/model_pass.cpp:93`](../../../src/renderer/passes/model_pass.cpp#L93), [`src/renderer/passes/model_pass.cpp:126`](../../../src/renderer/passes/model_pass.cpp#L126) |

## Functionality

Listed as `"model"` in `renderer.passes` (nearly every rendered scene).

**Construction** (src/renderer/passes/model_pass.cpp:22): storages `ModelC`, `ModelRenderable`, `Transform`; a free-able descriptor pool of 1024 material sets (one combined image sampler each), a repeat sampler, a 1x1 white texture, pipeline layout (view set, material set, push constants `ModelPC` = model matrix + colour).

**update()** (line 93, main thread): for every entity with `ModelC` (the model entities `ModelManager` creates), allocates a descriptor set for each material that has none (one image view per texture, shared; white when untextured), and with ray tracing (`RayMeshes` present) adds a `RayMesh` of kind Solid with one part per glTF part (colour = material base colour) and stores the id in `ModelC::ray_mesh`.

**record()** (line 126): returns when `RenderSettings::models` is false. For each `Transform` + `ModelRenderable` it looks up `ModelC` on `renderable.model` (skips when missing or without buffers), binds its buffers and draws each part with push constants matrix and `base_color * renderable.tint`, skipping materials not yet given a set.

## Lifecycle

### `update`

Main thread, may write: material descriptor sets into ModelC::materials[].set, ModelC::ray_mesh via RayMeshes::add (line 93).

### `record`

Reads Transform, ModelRenderable, ModelC, RenderSettings (line 126). Runs concurrently on two taskflow workers, once for the desktop target and once for the headset target (`Renderer::render`, src/renderer/renderer.cpp:229), inside the active render pass with viewport and scissor set; it only reads shared state through a `const entt::registry&`.

### `construct`

Storages, pool, sampler, white texture, layout (src/renderer/passes/model_pass.cpp:22).

### `createPipeline`

`model.vert.glsl` + `sceneFragmentShader("model")`, `ModelVertex` input (line 51).

### `destroy`

Destroys pipelines, image views, sampler, layouts, pool.

## Expected behaviour

- A model loaded during a frame's systems is drawn from that frame on (its sets are made in update before recording).
- Each ModelC with vertex and index buffers gets exactly one RayMesh with ray tracing (ray_mesh >= 0 afterwards).
- An instance whose target entity has no ModelC is silently skipped.
- RenderSettings::models false draws nothing.

## Ordering

After the scene passes it is listed after (usually last before ui). Its RayMeshes additions are built by `RayScene::update` later in the same `Renderer::render`. Models are loaded by `ModelManager` (BaseScene, Spawn, VRControl, world views). Scenes: every rendered scene (27 of them, e.g. base, forest, player_fps, walker_view, test_boxes_view, rig_anim, devita_view, ik_walk_slope).

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`ModelC`](../components/ModelC.md) | **RW** (readwrite) | view, try_get | update writes materials[].set and ray_mesh; record reads buffers, parts, materials |
| [`ModelRenderable`](../components/ModelRenderable.md) | **R** (read) | view | model entity and tint |
| [`Transform`](../components/Transform.md) | **R** (read) | view | instance matrix |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`RayMeshes`](../components/RayMeshes.md) | **RW** (readwrite) | find | with ray tracing: add() of each model's mesh |
| [`RenderSettings`](../components/RenderSettings.md) | **R** (read) | find | models on/off |

## Side effects

- Vulkan descriptor set allocation and image views on the main thread
- One white texture upload at construction
- Descriptor set writes (one combined image sampler per material)
- Records one indexed draw per model part per instance into each target's command buffer

## Tests

- captures tests/capture/*.capture.json (boxes and models in the shots)

