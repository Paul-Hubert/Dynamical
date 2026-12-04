# src/renderer/model

glTF models on the GPU.

## Files

| File | What it is |
|---|---|
| [`model.h`](../../../../../../src/renderer/model/model.h) | `ModelVertex` (position, normal, uv) and the `ModelC` component: vertex and index buffers, parts, materials (base colour, image, descriptor set filled by `ModelPass`), bounds, `ray_mesh` |
| [`gltf_loader.h`](../../../../../../src/renderer/model/gltf_loader.h), [`gltf_loader.cpp`](../../../../../../src/renderer/model/gltf_loader.cpp) | `loadGLTF(reg, path)`: tinygltf (`.gltf` / `.glb`), triangle primitives, POSITION / NORMAL / TEXCOORD_0, base colour factor and texture, node transforms of the default scene baked in; uploads through `Context::transfer`; throws on malformed files |
| [`model_manager.h`](../../../../../../src/renderer/model/model_manager.h), [`model_manager.cpp`](../../../../../../src/renderer/model/model_manager.cpp) | `ModelManager` context variable: `load(path)` creates one entity with `ModelC` per file (cached; `entt::null` and an error log on failure), `get(path)`, `add(key, MeshData)` for meshes built in code (one white material) |

## ECS

- [ModelC](../../../../components/ModelC.md) lives on its own entity created by `ModelManager`. Instances are other entities with `Transform` + `ModelRenderable` (`src/view/components/model_renderable.h`), whose `model` field points to it.
- [ModelManager](../../../../components/ModelManager.md) is emplaced by the `Renderer` constructor and erased in `Renderer::finish()`, after `reg.clear<ModelC>()`. The `ModelRenderable` scene component loads through it.
- `ModelPass::update` fills each material's descriptor set and, with ray tracing, gives the mesh to `RayMeshes` (`ray_mesh`); `ModelPass::record` and `RayScene` read it.

## Around it

Parent: [src/renderer](../README.md). Drawn by `ModelPass` ([passes](../passes/README.md)). Users of `ModelManager` are in `src/view` (spawns, world and animal views, VR hands, scene components).
