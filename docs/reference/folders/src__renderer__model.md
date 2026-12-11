---
title: "src/renderer/model"
kind: folder
generated: tools/gen_reference.py
---
# `src/renderer/model/`

glTF models: loading through tinygltf into one GPU vertex/index buffer per file (ModelC on its own entity) and the ModelManager cache context variable.

## How it fits together

`ModelManager` (context variable, emplaced by Renderer) -> `load(path)` -> `loadGLTF` (gltf_loader.cpp, uploads through `Context*`) -> entity with `ModelC`. Instances are `Transform` + `ModelRenderable` entities drawn by `pass:model`, which also gives each ModelC its material sets and ray mesh. `Renderer::finish` clears ModelC and erases ModelManager.

## Files

| File | Role |
|---|---|
| [`gltf_loader.cpp`](../../../src/renderer/model/gltf_loader.cpp) | loadGLTF: tinygltf parse, flatten default scene with baked node transforms, materials (base colour factor/texture), GPU upload |
| [`gltf_loader.h`](../../../src/renderer/model/gltf_loader.h) | loadGLTF declaration and supported subset |
| [`model.h`](../../../src/renderer/model/model.h) | ModelVertex and the ModelC component |
| [`model_manager.cpp`](../../../src/renderer/model/model_manager.cpp) | ModelManager: load (cached), add (code meshes), get |
| [`model_manager.h`](../../../src/renderer/model/model_manager.h) | ModelManager declaration |

## Systems implemented here

- [renderer:ModelManager](../systems/renderer_ModelManager.md): Context variable that loads glTF files (or code-built meshes) once and hands out the entity holding their ModelC.

## Components and context types defined here

- [`ModelC`](../components/ModelC.md) (component): GPU mesh of a loaded glTF file (or code mesh), on its own entity; instances point at that entity with ModelRenderable.
- [`ModelManager`](../components/ModelManager.md) (context): Context variable caching loaded glTF files (and code meshes) by path/key, mapping each to the entity that holds its ModelC.

