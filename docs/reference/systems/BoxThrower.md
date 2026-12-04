# BoxThrower

`BoxThrowerSys` · [`src/view/systems/base_scene.cpp`](../../../src/view/systems/base_scene.cpp) · scope Host · renderer yes · folder [src/view/systems](../folders/src/view/systems/README.md)

Left click throws a box from the desktop camera.

## Behaviour

**tick**: when `Input::leftClick` is set and ImGui does not want the mouse (UI already clears clicks over ImGui), `spawnBox` of 1 m at the camera position + 3 m along `forward()`, with an initial velocity of 25 m/s along `forward()`. The colour cycles from a function-static counter.

**preinit**, **init**, **finish**: nothing.

## Parameters

None.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [Transform](../components/Transform.md) | create | tick | `spawnBox` |
| [ModelRenderable](../components/ModelRenderable.md) | create | tick | `spawnBox` |
| [RigidBody](../components/RigidBody.md) | create | tick | dynamic box with `initial_velocity` |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [Input](../components/Input.md) | read | tick | `leftClick` |
| [Camera](../components/Camera.md) | read | tick | where from, which way |
| [ModelManager](../components/ModelManager.md) | readwrite | tick | `box.gltf` |

## Side effects

One entity with a physics body per click. Boxes are never removed.

## Order and dependencies

After `UI` (clicks over ImGui cleared) and `PlayerControl`; before `RigidBody` and `Physics`. Scenes: base, forest, forest_herds, vegetation_test, vr_roller.

## Tests

`tests/unit/base_scene.cpp` (T2.4 order). Capture `tests/capture/base_interactive.capture.json` (shot `interactive_thrown`) clicks to throw one.
