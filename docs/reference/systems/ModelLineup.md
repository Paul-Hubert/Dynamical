---
title: "ModelLineup"
kind: system
generated: tools/gen_reference.py
class: "ModelLineupSys"
scope: "Host"
---
# ModelLineup

At init, lines up every glTF file of `resources/models/` (except `box.gltf`) behind the spawn, scaled to 4 m tall, each with a box collider.

| | |
|---|---|
| Kind | system |
| Class | `ModelLineupSys` |
| Scope | Host |
| Needs renderer | yes |
| Sources | [`src/view/systems/system_list.h:33`](../../../src/view/systems/system_list.h#L33), [`src/view/systems/base_scene.cpp:62`](../../../src/view/systems/base_scene.cpp#L62) |

## Functionality

`init` (`base_scene.cpp:62`) iterates `./resources/models` (not its subfolders; errors ignored) for `.gltf`/`.glb` files other than `box.gltf`. Each file is loaded through `ModelManager` (skipped if loading fails); the bounds of its `ModelC` (`min`/`max`, read from the model entity) give a scale of 4 / height. An entity is created at x = -20, -12, -4, ... (8 m apart), z = 15, with y such that the model's lowest point is 2 m above the terrain surface. It gets `Transform` (uniform scale), `ModelRenderable` (no tint) and a dynamic `RigidBody` whose half extent and offset are the scaled bounds (a box collider around the model), so the models drop onto the terrain.

The order is the directory iteration order of the filesystem.

## Lifecycle

### `init`

Creates one dynamic, box-collided model entity per glTF file.

## Expected behaviour

- One entity per loadable glTF file of `resources/models/` (top level, not `box.gltf`), each about 4 m tall.

## Ordering

After `ChunkGenerator` (TerrainGenerator) and before `RigidBody`/`Physics`. Only in `base`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`ModelC`](../components/ModelC.md) | **RW** (readwrite) | get, create_entity, emplace | Bounds of each loaded model; the model entity and its `ModelC` are created by `ModelManager::load` on first load. |
| [`Transform`](../components/Transform.md) | **W** (write) | emplace | Position and scale of each lined-up model. |
| [`ModelRenderable`](../components/ModelRenderable.md) | **W** (write) | emplace | Points to the loaded model. |
| [`RigidBody`](../components/RigidBody.md) | **W** (write) | emplace | Dynamic body, half extent and offset from the bounds. |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`ModelManager`](../components/ModelManager.md) | **RW** (readwrite) | get | Loads each glTF (creates model entities, uploads GPU buffers). |
| [`TerrainGenerator`](../components/TerrainGenerator.md) | **R** (read) | get | `std::shared_ptr<TerrainGenerator>`: surface height at each slot. |

## Side effects

- Reads the `resources/models` directory and glTF files.
- Creates entities with dynamic Jolt bodies.
- GPU uploads of the models (ModelManager).
- Logs an error (ModelManager) for each glTF that fails to load.

## Scenes

| Scene | Lane |
|---|---|
| `base` | host.pre |

## Tests

- `T2.4` base system list (`tests/unit/base_scene.cpp`); `tests/capture/base.capture.json`

