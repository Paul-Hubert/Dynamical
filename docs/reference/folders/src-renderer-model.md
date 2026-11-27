# src/renderer/model

glTF 2.0 models: loaded once, flattened into one vertex and one index buffer with the node transforms baked in, held
by a `ModelC` on an entity of their own; instances are entities with `Transform` + `ModelRenderable`.

## Files

| File | What |
|---|---|
| `model.h` | `ModelVertex` (position, normal, uv), `ModelC` (buffers, parts, materials, bounds, `ray_mesh`) |
| `model_manager.h`, `model_manager.cpp` | `ModelManager` context variable: `load(path)`, `get(path)`, `add(key, MeshData)` |
| `gltf_loader.h`, `gltf_loader.cpp` | `loadGLTF(reg, path)`: tinygltf, triangles, POSITION / NORMAL / TEXCOORD_0, base colour factor and texture, node transforms; throws on malformed files |

## Components and context variables defined here

`ModelC` (component), `ModelManager` (context).

## Docs

[renderer.model_manager](../systems/renderer.model_manager.md), [pass.model](../systems/pass.model.md)
