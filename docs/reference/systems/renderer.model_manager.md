# renderer.model_manager

| | |
|---|---|
| Class | `dy::ModelManager` (`src/renderer/model/model_manager.h`, `model_manager.cpp`), `dy::loadGLTF` (`src/renderer/model/gltf_loader.*`) |
| Registered | not a system: a context variable emplaced by the `Renderer` constructor — scope Pass |
| Params | none |
| Runs | on demand, on the main thread, whenever a system calls `load`, `get` or `add` (usually in their init) |

## Purpose

Loads each glTF file (or code-built mesh) once and hands out the entity that holds its `ModelC`. Instances are other
entities with a `Transform` and a `ModelRenderable` pointing at that entity, drawn by `pass.model`.

## Behaviour

- `load(path)`: returns the cached entity; otherwise creates an entity and emplaces `ModelC` from `loadGLTF(reg, path)`;
  on an exception logs `Could not load model <path> : <what>` and returns `entt::null` (the created entity stays empty).
- `loadGLTF`: `.glb` binary or `.gltf` text through tinygltf (warnings logged, failure throws); triangle primitives
  only; POSITION, NORMAL, TEXCOORD_0 and indices; node transforms of the default scene baked into the vertices; base
  colour factor and texture (each image uploaded once); bounds; vertex and index buffers through the transfer queue with
  `Context::rayInputUsage()`. No skins, morph targets, sparse accessors.
- `add(key, MeshData)`: a mesh built in code (WorldView's capsules), cached under `key`, one white material, one part.
- `get(path)`: the cached entity or `entt::null`.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `ModelC` | component | W | create entity, emplace |
| `Context` | context | R | get (`Context*`) |

## Side effects

- Reads model files; GPU uploads; logs.

## Interactions

- `Renderer::finish` clears `ModelC` and erases `ModelManager` before the device is destroyed.
- `pass.model` creates material sets and ray meshes for each `ModelC`.

## Tests and scenes

Scenes with models: `base` (`ModelLineup`, `BoxRing`), `test_boxes_view`; captures `base.capture.json`,
`worlds_boxes.capture.json`.
