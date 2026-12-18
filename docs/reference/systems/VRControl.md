---
title: "VRControl"
kind: system
generated: tools/gen_reference.py
class: "VRControlSys"
scope: "Host"
---
# VRControl

VR locomotion of the play area (left stick move, right stick turn), right-trigger box throwing, and kinematic box hands that follow the controllers.

| | |
|---|---|
| Kind | system |
| Class | `VRControlSys` |
| Scope | Host |
| Needs renderer | yes |
| Sources | [`src/view/systems/system_list.h:27`](../../../src/view/systems/system_list.h#L27), [`src/view/systems/vr_control.cpp:29`](../../../src/view/systems/vr_control.cpp#L29), [`src/view/systems/vr_control.cpp:33`](../../../src/view/systems/vr_control.cpp#L33), [`src/view/systems/vr_control.cpp:61`](../../../src/view/systems/vr_control.cpp#L61) |

## Functionality

`preinit` emplaces the file-local `VRHands` context variable (two entity handles, `vr_control.cpp:19`).

`init` (`vr_control.cpp:33`) puts `VRRig::position.y` on the terrain surface at the origin (when a `TerrainGenerator` exists). If `VRInput` exists and is `enabled` (a headset was found) and `resources/models/box.gltf` loads through `ModelManager`, it creates two hand entities: `Transform` (zero scale), `ModelRenderable` (the box, blue for the left hand, red for the right) and a kinematic `RigidBody` with half extent 0.04 m (`hand_size` 0.08). Kinematic bodies follow their `Transform` (the physics system moves them), so the hands push dynamic bodies around.

`tick` (`vr_control.cpp:61`) does nothing unless `VRInput::session_running`. When the session is focused:

- **left stick** (if `VRRig::stick_locomotion`, deflection > 0.15 and the head pose is valid): moves the rig on the horizontal plane along the head's forward direction turned into the world (`rig.transform()`), at 4 m/s full deflection, then puts the rig on the terrain surface;
- **right stick x** beyond 0.3: smooth turn, `rig.yaw -= x * 1.5 rad/s * dt`;
- **right trigger press** (`trigger_pressed`, an edge) with a valid pose: `spawnBox` a 0.3 m box 0.2 m in front of the controller, with 1.5x the controller's linear velocity turned into the world.

Then, focused or not, every created hand gets the controller pose in world space (`world_from_stage * pose.position`, rotation `angleAxis(rig.yaw) * pose.rotation`) and a scale of 0.08 when tracked, 0 when not (hidden).

VRRoller turns `stick_locomotion` off so the left stick drives the sphere instead.

## Lifecycle

### `preinit`

Emplaces `VRHands`.

### `init`

Rig on the ground; two kinematic hand boxes when a headset is enabled.

### `tick`

Stick locomotion/turn, trigger box throw, hand transforms from the controller poses.

## Expected behaviour

- Without an enabled headset no hand entities exist and tick returns early.
- With `stick_locomotion` false the left stick does not move the rig.
- Untracked controllers have hand scale 0.

## Ordering

After `PlayerControl` in `base`, `forest`, `forest_herds`, `vegetation_test`, `animals_test`, `animals_gait`, `vr_roller`. In `vr_roller` it comes after `VRRoller`, which moves the play area first so the hands are placed in the moved area. Before `RigidBody`/`Physics` so the new box and kinematic hands are simulated this frame.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Transform`](../components/Transform.md) | **RW** (readwrite) | emplace, get | Hand entities: created in init, position/rotation/scale written each tick; thrown boxes via `spawnBox`. |
| [`ModelRenderable`](../components/ModelRenderable.md) | **W** (write) | emplace | Hands (box model, tinted); thrown boxes via `spawnBox`. |
| [`RigidBody`](../components/RigidBody.md) | **W** (write) | emplace | Kinematic hand bodies (half extent 0.04); dynamic thrown boxes via `spawnBox` (half extent, `initial_velocity`). |
| [`ModelC`](../components/ModelC.md) | **W** (write) | create_entity, emplace | Through `ModelManager::load`: the first load of `box.gltf` creates the model entity holding its `ModelC` (GPU buffers uploaded). |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`VRHands`](../components/VRHands.md) | **RW** (readwrite) | emplace, get | File-local context variable holding the two hand entities. |
| [`VRRig`](../components/VRRig.md) | **RW** (readwrite) | get | Position (stick, ground height) and yaw (turn); `stick_locomotion` and `transform()` read. |
| [`VRInput`](../components/VRInput.md) | **R** (read) | find | `enabled`, `session_running`, `focused`, head pose, thumbsticks, trigger edge, controller poses and linear velocity. |
| [`TerrainGenerator`](../components/TerrainGenerator.md) | **R** (read) | find | `std::shared_ptr<TerrainGenerator>`: surface height under the rig. |
| [`ModelManager`](../components/ModelManager.md) | **RW** (readwrite) | get | Loads `resources/models/box.gltf` (creates the model entity on first load); `load` adds the model to its cache on first use. |

## Side effects

- Creates two hand entities with kinematic Jolt bodies (init).
- Creates a dynamic box entity with a Jolt body on each right-trigger press.
- Loads a glTF model (GPU upload by ModelManager).

## Scenes

| Scene | Lane |
|---|---|
| `animals_gait` | host.pre |
| `animals_test` | host.pre |
| `base` | host.pre |
| `forest` | host.pre |
| `forest_herds` | host.pre |
| `vegetation_test` | host.pre |
| `vr_roller` | host.pre |

## Tests

- Base system list `T2.4` (`tests/unit/base_scene.cpp`). Not run in a headset by the tests.

## See also

- [docs/players.md](../../players.md)

