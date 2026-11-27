# pass.model

| | |
|---|---|
| Class | `dy::ModelPass` (`src/renderer/passes/model_pass.h`, `src/renderer/passes/model_pass.cpp`) |
| Registered | not a system: created by the `Renderer` when the scene's `renderer.passes` lists `"model"`; pass name `Model` — scope Pass |
| Params | none |
| Runs | `update()` on the main thread before `RayScene::update`; `record()` on both targets in parallel |

## Purpose

Draws the glTF models: every entity with a `Transform` and a `ModelRenderable` points at an entity holding a `ModelC`
(loaded by `ModelManager`). With ray tracing every model also casts shadows: its mesh is given to the rays.

## Behaviour

- Constructor: creates the `ModelC`, `ModelRenderable`, `Transform` storages; a descriptor pool of 1024 material sets
  (free-able); a repeat trilinear sampler; a white 1x1 texture for untextured materials; layout = view set + material
  set, push constants `ModelPC` (model matrix, colour).
- `createPipeline`: `model.vert.glsl.spv` + `sceneFragmentShader("model")`, `ModelVertex` input (position, normal, uv).
- `update`: for every `ModelC`, each material without a set gets one (`makeMaterialSet`: an image view per texture,
  cached by image); with `RayMeshes` and `ray_mesh < 0`, adds a Solid `RayMesh` (one part per `ModelC::Part`, colour
  = base colour) and stores its index in `ModelC::ray_mesh`.
- `record` (const registry): returns when `RenderSettings::models` is false; for each `Transform + ModelRenderable`
  whose model entity has a `ModelC` with buffers: binds them, and per part with a material set pushes
  (matrix, `base_color * ModelRenderable::tint`), binds the material set and draws indexed.

Material sets are created in `update` so that `record` never allocates while both targets record.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `ModelC` | component | RW | view (update writes `Material::set`, `ray_mesh`), try_get (record) |
| `ModelRenderable` | component | R | const view |
| `Transform` | component | R | const view |
| `RayMeshes` | context | RW | find, `add` |
| `RenderSettings` | context | R | find (`models`) |

## Side effects

- Descriptor sets and image views on the device; draws per view.

## Interactions

- `renderer.model_manager` creates the `ModelC` entities; `ModelLineup`, `BoxRing`, `BoxThrower`, players, etc. create
  `ModelRenderable` instances.
- `renderer.ray_scene` instances models by `ModelC::ray_mesh` with the Static or Dynamic mask (by `RigidBody::motion`).

## Tests and scenes

Captures `base.capture.json`, `worlds_boxes.capture.json`, `player_*.capture.json`.
