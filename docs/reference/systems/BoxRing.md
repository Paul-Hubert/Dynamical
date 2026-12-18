---
title: "BoxRing"
kind: system
generated: tools/gen_reference.py
class: "BoxRingSys"
scope: "Host"
---
# BoxRing

At init, drops a ring of 12 coloured dynamic boxes on the terrain around the spawn.

| | |
|---|---|
| Kind | system |
| Class | `BoxRingSys` |
| Scope | Host |
| Needs renderer | yes |
| Sources | [`src/view/systems/system_list.h:30`](../../../src/view/systems/system_list.h#L30), [`src/view/systems/base_scene.cpp:31`](../../../src/view/systems/base_scene.cpp#L31) |

## Functionality

Part of the `base` demo (master's SceneSys split in three). `init` (`base_scene.cpp:31`) reads the `std::shared_ptr<TerrainGenerator>` context variable (required: created by `ChunkGenerator` in preinit) and spawns 12 boxes at angles i * 30 deg on a 25 m circle around the origin. Box i has size 1 + (i mod 4) m, its height is the terrain surface + size + 4 m (so it falls), its colour follows the angle, and its rotation is `angleAxis(angle, normalize(1, 1, 0))`.

`spawnBox` (`src/view/spawn.cpp:13`) loads `resources/models/box.gltf` through `ModelManager` and creates an entity with `Transform` (scale = size), `ModelRenderable` (tint) and a dynamic `RigidBody` (half extent size/2, `initial_velocity`); it returns `entt::null` without creating anything if the model is missing.

`tick` and the other stages do nothing.

## Lifecycle

### `init`

Spawns the 12 boxes.

## Expected behaviour

- Exactly 12 boxes (if `box.gltf` loads), each above the terrain surface, falling onto it once Physics runs.

## Ordering

After `ChunkGenerator` (which creates the `TerrainGenerator` in preinit) and before `RigidBody`/`Physics`. Only in `base`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Transform`](../components/Transform.md) | **RW** (readwrite) | emplace, get | Created by `spawnBox`, rotation then set. |
| [`ModelRenderable`](../components/ModelRenderable.md) | **W** (write) | emplace | Through `spawnBox`. |
| [`RigidBody`](../components/RigidBody.md) | **W** (write) | emplace | Dynamic box bodies through `spawnBox`. |
| [`ModelC`](../components/ModelC.md) | **W** (write) | create_entity, emplace | Through `ModelManager::load`: the first load of `box.gltf` creates the model entity holding its `ModelC` (GPU buffers uploaded). |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`TerrainGenerator`](../components/TerrainGenerator.md) | **R** (read) | get | `std::shared_ptr<TerrainGenerator>`: `surfaceHeight` under each box. |
| [`ModelManager`](../components/ModelManager.md) | **RW** (readwrite) | get | Loads the box model (through `spawnBox`); `load` adds the model to its cache on first use. |

## Side effects

- Creates 12 entities with dynamic Jolt bodies.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

## Scenes

| Scene | Lane |
|---|---|
| `base` | host.pre |

## Tests

- `T2.4` base system list (`tests/unit/base_scene.cpp`); `tests/capture/base.capture.json`

