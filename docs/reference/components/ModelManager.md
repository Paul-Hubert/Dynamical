---
title: "ModelManager"
kind: context
generated: tools/gen_reference.py
header: "src/renderer/model/model_manager.h:15"
registered_as: ""
---
# ModelManager

Context variable caching loaded glTF files (and code meshes) by path/key, mapping each to the entity that holds its ModelC.

| | |
|---|---|
| Kind | context |
| Header | [`src/renderer/model/model_manager.h:15`](../../../src/renderer/model/model_manager.h#L15) |

## Description

`load(path)` loads once (entt::null on failure), `get(path)` looks up without loading, `add(key, MeshData)` caches a mesh built in code. See renderer:ModelManager.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `reg` | `entt::registry&` |  | registry the model entities are created in |
| `models` | `std::unordered_map<std::string, entt::entity>` | {} | path or key -> model entity (private) |

## Lifecycle

Emplaced by the Renderer constructor, erased in Renderer::finish. Absent in headless runs.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [AnimalAgentView](../systems/AnimalAgentView.md), [BoxRing](../systems/BoxRing.md), [BoxThrower](../systems/BoxThrower.md), [DebugMenu](../systems/DebugMenu.md), [GaitView](../systems/GaitView.md), [ModelLineup](../systems/ModelLineup.md), [PlayerModels](../systems/PlayerModels.md), [SphereView](../systems/SphereView.md), [VRControl](../systems/VRControl.md) |
| **W** write | [renderer:Renderer](../systems/renderer_Renderer.md) |
| **RW** readwrite | [WorldView](../systems/WorldView.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AnimalAgentView](../systems/AnimalAgentView.md) | system | Host | **R** | get | Box primitive for the chequer. |
| [BoxRing](../systems/BoxRing.md) | system | Host | **R** | get | Loads the box model (through `spawnBox`). |
| [BoxThrower](../systems/BoxThrower.md) | system | Host | **R** | get | Box model, through `spawnBox`. |
| [DebugMenu](../systems/DebugMenu.md) | system | Host | **R** | get | Through `spawnBox` (box model). |
| [GaitView](../systems/GaitView.md) | system | Host | **R** | find | Box and sphere primitives. |
| [ModelLineup](../systems/ModelLineup.md) | system | Host | **R** | get | Loads each glTF (creates model entities, uploads GPU buffers). |
| [PlayerModels](../systems/PlayerModels.md) | system | Host | **R** | find | Loads the box model. |
| [SphereView](../systems/SphereView.md) | system | Host | **R** | find | Loads the box primitive. |
| [VRControl](../systems/VRControl.md) | system | Host | **R** | get | Loads `resources/models/box.gltf` (creates the model entity on first load). |
| [WorldView](../systems/WorldView.md) | system | Host | **RW** | find | `load` primitives, `add` generated capsule meshes (new model entities, GPU uploads). |
| [renderer:Renderer](../systems/renderer_Renderer.md) | renderer |  | **W** | emplace, erase | emplaced in the constructor, erased in finish() |

## Side effects of those systems

### [AnimalAgentView](../systems/AnimalAgentView.md)

- Creates host entities (one skin per world, 800 chequer tiles with `marks`).
- Loads the animal library from disk (preinit) and logs.
- Writes a CSV file every frame with `log`.
- ImGui window `Animal`.

### [BoxRing](../systems/BoxRing.md)

- Creates 12 entities with dynamic Jolt bodies.

### [BoxThrower](../systems/BoxThrower.md)

- Creates a dynamic box entity with a Jolt body per click.

### [DebugMenu](../systems/DebugMenu.md)

- ImGui window `Dynamical`.
- Creates torch entities and dynamic boxes with Jolt bodies on demand; destroys torch entities on demand.

### [GaitView](../systems/GaitView.md)

- Creates and reuses host marker entities (destroyed at finish).
- ImGui window `Gait`.

### [ModelLineup](../systems/ModelLineup.md)

- Reads the `resources/models` directory and glTF files.
- Creates entities with dynamic Jolt bodies.
- GPU uploads of the models (ModelManager).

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

### [renderer:Renderer](../systems/renderer_Renderer.md)

- Creates the SDL window, Vulkan instance/device, OpenXR session
- GPU submissions every frame (transfer, compute, one graphics submit), presents the swapchain, ends the OpenXR frame
- Taskflow: two recording tasks a frame
- Waits on fences (blocks when the GPU or the monitor is slower)
- Logs an error for unknown pass names

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/view/systems/base_scene.cpp:64`](../../../src/view/systems/base_scene.cpp#L64) | **RW** | loads the scene's models |
| [`src/view/spawn.cpp:15`](../../../src/view/spawn.cpp#L15) | **RW** | loads the box model |
| [`src/view/systems/vr_control.cpp:44`](../../../src/view/systems/vr_control.cpp#L44) | **RW** | box thrown by the right trigger |
| [`src/view/world_view.cpp:53`](../../../src/view/world_view.cpp#L53) | **RW** | shapes of world bodies |
| [`src/view/register_view.cpp:69`](../../../src/view/register_view.cpp#L69) | **RW** | model components from scene files |
| [`src/view/sphere_view.cpp:57`](../../../src/view/sphere_view.cpp#L57) | **RW** |  |
| [`src/view/gait_view.cpp:57`](../../../src/view/gait_view.cpp#L57) | **RW** |  |
| [`src/view/animal_view.cpp:132`](../../../src/view/animal_view.cpp#L132) | **RW** |  |
| [`src/view/player_input.cpp:129`](../../../src/view/player_input.cpp#L129) | **RW** |  |

