# VRControl

| | |
|---|---|
| Class | `dy::VRControlSys` (`src/view/systems/system_list.h` via `DEFINE_SYSTEM`, `src/view/systems/vr_control.cpp`) |
| Registered | `src/view/register_view.cpp` — scope Host, needs renderer yes |
| Params | none |
| Runs | host pre, after `PlayerControl`, before `RigidBody` / `Physics` (its hand bodies are kinematic); in `vr_roller` after `VRRoller` |

## Purpose

VR locomotion for the scenes without a physical player: left stick moves the play area on the ground, right stick
turns it, the right trigger throws a box with the hand's velocity; two coloured boxes with kinematic bodies follow the
controllers.

## Behaviour

- **preinit**: `reg.ctx().emplace<VRHands>()` (file-local struct in `vr_control.cpp`: two `entt::entity`, null).
- **init**:
  1. Puts `VRRig::position.y` on `TerrainGenerator::surfaceHeight(0, 0)` when the generator exists.
  2. Stops if there is no `VRInput` or `!VRInput::enabled` (no headset): no hand entities.
  3. Loads `./resources/models/box.gltf` through `ModelManager` (stops if missing).
  4. For each hand: creates an entity with `Transform` (scale 0), `ModelRenderable` (blue left, red right) and a
     kinematic `RigidBody` box of half extent 0.04 m.
- **tick** (returns without a `VRInput` or while `!session_running`):
  - Only while `VRInput::focused`:
    - Left stick (|stick| > 0.15, `VRRig::stick_locomotion` true, valid head): horizontal forward from the head's
      rotation in world space, `rig.position += (forward * y + right * x) * 4 m/s * dt`, then y on the heightfield.
    - Right stick x (|x| > 0.3): `rig.yaw -= x * 1.5 rad/s * dt`.
    - Right trigger press (`trigger_pressed`, valid pose): `spawnBox` 0.2 m ahead of the controller, size 0.3, with
      1.5 x the controller's linear velocity in world space.
  - Always: each existing hand entity's `Transform` = the controller pose in world space (rig transform), rotation
    `angleAxis(rig.yaw) * pose.rotation`, scale 0.08 when the pose is valid, else 0 (hidden).
- **finish**: empty. The hand entities are not destroyed.

`VRRoller` sets `VRRig::stick_locomotion = false` in its init: the left stick is then its command, not locomotion.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `VRHands` | context | RW | `ctx().emplace` in preinit, `ctx().get` |
| `VRRig` | context | RW | `ctx().get`: position, yaw; reads `stick_locomotion`, `transform()` |
| `VRInput` | context | R | `ctx().find`: session, focus, head, sticks, trigger, poses |
| `TerrainGenerator` | context | R | `ctx().find<std::shared_ptr<TerrainGenerator>>()` |
| `ModelManager` | context | RW | `ctx().get`: `load` (creates the model entity the first time) |
| `ModelC` | component | W | emplaced on a new model entity by `ModelManager::load` |
| `Transform` | component | RW | `emplace` on the hands; `get` and written every tick; emplaced by `spawnBox` |
| `ModelRenderable` | component | W | `emplace` on the hands and by `spawnBox` |
| `RigidBody` | component | W | `emplace` (kinematic hands; dynamic boxes through `spawnBox`) |

## Side effects

- Creates two hand entities at init (with a headset), and one box entity per trigger press (Jolt bodies made later by
  `RigidBody`). Boxes are never destroyed.

## Interactions

- `VRActions` (renderer, `prepare()`) writes `VRInput` before the systems tick.
- `RigidBody` / `Physics` after it create the bodies and move the kinematic hands to their `Transform`.
- In `vr_roller`, after `VRRoller`, which moves the play area: the hands are placed in the moved area.

## Tests and scenes

No automated test (needs a headset). Scenes: `base`, `forest`, `forest_herds`, `vegetation_test`, `animals_test`,
`animals_gait`, `vr_roller`.
