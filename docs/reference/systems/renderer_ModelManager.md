---
title: "renderer:ModelManager"
kind: renderer
generated: tools/gen_reference.py
class: "ModelManager"
scope: ""
---
# renderer:ModelManager

Context variable that loads glTF files (or code-built meshes) once and hands out the entity holding their ModelC.

| | |
|---|---|
| Kind | renderer |
| Class | `ModelManager` |
| Needs renderer | yes |
| Sources | [`src/renderer/model/model_manager.h:15`](../../../src/renderer/model/model_manager.h#L15), [`src/renderer/model/model_manager.cpp:18`](../../../src/renderer/model/model_manager.cpp#L18), [`src/renderer/model/model_manager.cpp:37`](../../../src/renderer/model/model_manager.cpp#L37), [`src/renderer/model/gltf_loader.cpp:111`](../../../src/renderer/model/gltf_loader.cpp#L111) |

## Functionality

Emplaced by the `Renderer` constructor (src/renderer/renderer.cpp:45), erased in `Renderer::finish`.

`load(path)` (src/renderer/model/model_manager.cpp:18): returns the cached entity for the path; otherwise creates an entity and emplaces `ModelC` from `loadGLTF(reg, path)` (src/renderer/model/gltf_loader.cpp:111: tinygltf, default scene flattened with node transforms baked in, POSITION/NORMAL/TEXCOORD_0, base colour factor and texture; buffers created through `Context*` with `rayInputUsage`). On an exception it logs an error and returns `entt::null` (the failed entity created before the throw is left without a component).

`add(key, MeshData)` (line 37): caches a mesh built in code (capsules of WorldView, players) as one white material and one part, computing its bounds.

`get(path)` returns the cached entity or `entt::null`. Instances are other entities with `Transform` + `ModelRenderable { model = that entity }`; `pass:model` gives the ModelC its material sets and ray mesh.

## Lifecycle

### `finish`

Renderer::finish clears every ModelC and erases the ModelManager.

### `construct`

Emplaced by Renderer's constructor.

### `load`

On demand from systems and views (BaseScene, Spawn, VRControl, WorldView, SphereView, GaitView, AnimalView, PlayerInput).

## Expected behaviour

- A path is loaded at most once; repeated loads return the same entity.
- An unreadable file returns entt::null and logs an error.
- Only valid while the renderer exists (headless worlds have no ModelManager).

## Ordering

Available to every system of a rendered scene (the Renderer is made first).

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`ModelC`](../components/ModelC.md) | **W** (write) | create_entity, emplace | one entity per loaded file or code mesh |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Context`](../components/Context.md) | **R** (read) | get | transfer queue for the buffer/texture uploads (add, loadGLTF) |

## Side effects

- Reads glTF/glb files and their images
- Creates entities
- GPU uploads
- Logs load errors

## Tests

- tests/unit/base_scene.cpp

