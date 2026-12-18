---
title: "ModelRenderable"
kind: component
generated: tools/gen_reference.py
header: "src/view/components/model_renderable.h:10"
registered_as: "ModelRenderable"
---
# ModelRenderable

Draws the glTF model held by another entity (a `ModelManager` model entity with `ModelC`) at this entity's `Transform`, with a tint.

| | |
|---|---|
| Kind | component |
| Header | [`src/view/components/model_renderable.h:10`](../../../src/view/components/model_renderable.h#L10) |
| Scene name | `ModelRenderable` |

## Description

An instance of a model: `model` is the entity created by `ModelManager::load`/`add` that holds the `ModelC` (vertex/index ranges and bounds); the instance entity also needs a `Transform` (position, rotation, scale applied to the model). Drawn by the `model` render pass and, with ray tracing, added to the ray scene. Registered as a scene component (`src/view/register_view.cpp:61`) with fields `path` (relative to `./resources/`) and `tint`; the factory needs the renderer's `ModelManager` and throws `ComponentError` without it or when the model cannot be loaded; it serializes only `tint`. Headless worlds use `ModelRef` instead; in `dynamical` the view systems turn world bodies into host entities with `ModelRenderable` (WorldView).

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `model` | `entt::entity` | (constructor argument) | Entity holding the `ModelC`, owned by `ModelManager`. |
| `tint` | `glm::vec4` | (1, 1, 1, 1) | RGBA colour multiplied with the model's. |

## Lifecycle

Created by scene entities (`"ModelRenderable": {"path": ..., "tint": ...}`), `spawnBox`, VRControl (hands), ModelLineup, PlayerModels, WorldView, SphereView, GaitView and AnimalAgentView (markers/tiles). Removed with its entity (WorldView, SphereView, GaitView destroy their own at finish or when the source goes away).

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [pass:model](../systems/pass_model.md), [renderer:RayScene](../systems/renderer_RayScene.md) |
| **W** write | [AnimalAgentView](../systems/AnimalAgentView.md), [BoxRing](../systems/BoxRing.md), [BoxThrower](../systems/BoxThrower.md), [DebugMenu](../systems/DebugMenu.md), [ModelLineup](../systems/ModelLineup.md), [PlayerModels](../systems/PlayerModels.md), [VRControl](../systems/VRControl.md), [WorldView](../systems/WorldView.md) |
| **RW** readwrite | [GaitView](../systems/GaitView.md), [SphereView](../systems/SphereView.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AnimalAgentView](../systems/AnimalAgentView.md) | system | Host | **W** | emplace | Host chequer tiles (box primitive). |
| [BoxRing](../systems/BoxRing.md) | system | Host | **W** | emplace | Through `spawnBox`. |
| [BoxThrower](../systems/BoxThrower.md) | system | Host | **W** | emplace | Through `spawnBox`. |
| [DebugMenu](../systems/DebugMenu.md) | system | Host | **W** | emplace | Boxes dropped through `spawnBox`. |
| [GaitView](../systems/GaitView.md) | system | Host | **RW** | emplace, get, create_entity, destroy_entity | Host marker entities: model and tint. |
| [ModelLineup](../systems/ModelLineup.md) | system | Host | **W** | emplace | Points to the loaded model. |
| [PlayerModels](../systems/PlayerModels.md) | system | Host | **W** | view, emplace | Exclude filter, then emplaced. |
| [SphereView](../systems/SphereView.md) | system | Host | **RW** | emplace, get, create_entity, destroy_entity | Host marker entities: model and per-frame tint. |
| [VRControl](../systems/VRControl.md) | system | Host | **W** | emplace | Hands (box model, tinted); thrown boxes via `spawnBox`. |
| [WorldView](../systems/WorldView.md) | system | Host | **W** | emplace, destroy_entity | Host entities. |
| [pass:model](../systems/pass_model.md) | pass |  | **R** | view | model entity and tint |
| [renderer:RayScene](../systems/renderer_RayScene.md) | renderer |  | **R** | view | model entity of an instance |

## Side effects of those systems

### [AnimalAgentView](../systems/AnimalAgentView.md)

- Creates host entities (one skin per world, 800 chequer tiles with `marks`).
- Loads the animal library from disk (preinit) and logs.
- Writes a CSV file every frame with `log`.
- ImGui window `Animal`.

### [BoxRing](../systems/BoxRing.md)

- Creates 12 entities with dynamic Jolt bodies.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

### [BoxThrower](../systems/BoxThrower.md)

- Creates a dynamic box entity with a Jolt body per click.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

### [DebugMenu](../systems/DebugMenu.md)

- ImGui window `Dynamical`.
- Creates torch entities and dynamic boxes with Jolt bodies on demand; destroys torch entities on demand.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

### [GaitView](../systems/GaitView.md)

- Creates and reuses host marker entities (destroyed at finish).
- ImGui window `Gait`.

### [ModelLineup](../systems/ModelLineup.md)

- Reads the `resources/models` directory and glTF files.
- Creates entities with dynamic Jolt bodies.
- GPU uploads of the models (ModelManager).
- Logs an error (ModelManager) for each glTF that fails to load.

### [PlayerModels](../systems/PlayerModels.md)

_None._

### [SphereView](../systems/SphereView.md)

- Creates up to 5 host entities (destroyed at finish).
- ImGui window `Sphere roller`; collapses other windows on first use.

### [VRControl](../systems/VRControl.md)

- Creates two hand entities with kinematic Jolt bodies (init).
- Creates a dynamic box entity with a Jolt body on each right-trigger press.
- Loads a glTF model (GPU upload by ModelManager).

### [WorldView](../systems/WorldView.md)

- Creates and destroys host entities.
- Generates capsule meshes and uploads them (ModelManager).

### [pass:model](../systems/pass_model.md)

- Vulkan descriptor set allocation and image views on the main thread
- One white texture upload at construction
- Descriptor set writes (one combined image sampler per material)
- Records one indexed draw per model part per instance into each target's command buffer

### [renderer:RayScene](../systems/renderer_RayScene.md)

- GPU acceleration structure builds and refits recorded in the compute command buffer each frame
- GPU memory allocations (scratch, structures, geometry table, instance buffers)
- Entt signal on ChunkTriangles destruction
- Tracy GPU zones `Ray scene`, `Build bottom structures`, `Build top structure`

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/renderer/passes/model_pass.cpp:136`](../../../src/renderer/passes/model_pass.cpp#L136) | **R** | Draws every `Transform` + `ModelRenderable` (storage created at `model_pass.cpp:25`). |
| [`src/renderer/lighting/ray_scene.cpp:578`](../../../src/renderer/lighting/ray_scene.cpp#L578) | **R** | Model instances in the ray tracing scene. |
| [`src/view/spawn.cpp:13`](../../../src/view/spawn.cpp#L13) | **W** | `spawnBox` emplaces one on each box. |
| [`src/view/register_view.cpp:61`](../../../src/view/register_view.cpp#L61) | **W** | Scene component factory (emplace_or_replace) and serializer. |

