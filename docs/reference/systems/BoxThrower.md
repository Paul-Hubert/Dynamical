---
title: "BoxThrower"
kind: system
generated: tools/gen_reference.py
class: "BoxThrowerSys"
scope: "Host"
---
# BoxThrower

Left click (not over ImGui) throws a 1 m box from the desktop camera at 25 m/s.

| | |
|---|---|
| Kind | system |
| Class | `BoxThrowerSys` |
| Scope | Host |
| Needs renderer | yes |
| Sources | [`src/view/systems/system_list.h:36`](../../../src/view/systems/system_list.h#L36), [`src/view/systems/base_scene.cpp:113`](../../../src/view/systems/base_scene.cpp#L113) |

## Functionality

`tick` (`base_scene.cpp:113`): when `Input::leftClick` is set and ImGui does not want the mouse, it spawns a 1 m box 3 m in front of the `Camera` along `camera.forward()`, with initial velocity `forward * 25`. A function-static counter gives each box a different pastel colour (the counter is shared by all instances and kept across scenes in one process).

`spawnBox` (`src/view/spawn.cpp:13`) loads `resources/models/box.gltf` through `ModelManager` and creates an entity with `Transform` (scale = size), `ModelRenderable` (tint) and a dynamic `RigidBody` (half extent size/2, `initial_velocity`); it returns `entt::null` without creating anything if the model is missing.

## Lifecycle

### `tick`

Spawns a box on each left click.

## Expected behaviour

- One box per left click outside ImGui windows.

## Ordering

After `UI` (which clears `leftClick` over ImGui) and `PlayerControl` (camera), before `RigidBody`/`Physics`. In `base`, `forest`, `forest_herds`, `vegetation_test`, `vr_roller`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Transform`](../components/Transform.md) | **W** (write) | emplace | Through `spawnBox`. |
| [`ModelRenderable`](../components/ModelRenderable.md) | **W** (write) | emplace | Through `spawnBox`. |
| [`RigidBody`](../components/RigidBody.md) | **W** (write) | emplace | Dynamic body with `initial_velocity`, through `spawnBox`. |
| [`ModelC`](../components/ModelC.md) | **W** (write) | create_entity, emplace | Through `ModelManager::load`: the first load of `box.gltf` creates the model entity holding its `ModelC` (GPU buffers uploaded). |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Input`](../components/Input.md) | **R** (read) | get | `leftClick`. |
| [`Camera`](../components/Camera.md) | **R** (read) | get | Position and forward direction. |
| [`ModelManager`](../components/ModelManager.md) | **RW** (readwrite) | get | Box model, through `spawnBox`; `load` adds the model to its cache on first use. |

## Side effects

- Creates a dynamic box entity with a Jolt body per click.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

## Scenes

| Scene | Lane |
|---|---|
| `base` | host.pre |
| `forest` | host.pre |
| `forest_herds` | host.pre |
| `vegetation_test` | host.pre |
| `vr_roller` | host.pre |

## Tests

- `T2.4` base system list (`tests/unit/base_scene.cpp`); `tests/capture/base_interactive.capture.json` (scripted click)

