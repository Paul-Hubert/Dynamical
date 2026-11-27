# BoxThrower

| | |
|---|---|
| Class | `dy::BoxThrowerSys` (`src/view/systems/system_list.h` via `DEFINE_SYSTEM`, `src/view/systems/base_scene.cpp`) |
| Registered | `src/view/register_view.cpp` — scope Host, needs renderer yes |
| Params | none |
| Runs | host pre, after `UI` (which clears clicks over windows) and the camera owners, before `RigidBody` / `Physics` |

## Purpose

Left click throws a 1 m dynamic box from the desktop camera at 25 m/s.

## Behaviour

- **tick**: when `Input::leftClick` and ImGui does not want the mouse: a function-static counter gives a colour,
  `spawnBox(camera.position + forward * 3, 1, colour, forward * 25)`.
- **preinit**, **init**, **finish**: empty.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Input` | context | R | `ctx().get`: `leftClick` |
| `Camera` | context | R | `ctx().get`: position, `forward()` |
| `ModelManager` | context | RW | through `spawnBox` |
| `ModelC` | component | W | made by `ModelManager::load` on first use |
| `Transform` | component | W | emplaced by `spawnBox` |
| `ModelRenderable` | component | W | emplaced by `spawnBox` |
| `RigidBody` | component | W | emplaced by `spawnBox` (`initial_velocity`) |

## Side effects

- One entity per click, never destroyed.

## Interactions

- `RigidBody` gives the box its Jolt body with `initial_velocity` on its next tick.

## Tests and scenes

"P1 check: scripted input flies the camera, throws a box and toggles the grass" (`tests/capture/base_interactive.capture.json`).
Scenes `base`, `forest`, `forest_herds`, `vegetation_test`, `vr_roller`.
