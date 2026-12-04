# VRControl

`VRControlSys` · [`src/view/systems/vr_control.cpp`](../../../src/view/systems/vr_control.cpp) · scope Host · renderer yes · folder [src/view/systems](../folders/src/view/systems/README.md)

The simple VR controls of the scenes without a physical player: left stick walks the play area over the ground, right stick turns it, right trigger throws a box, and two small kinematic boxes follow the controllers (and push dynamic bodies). The physical VR player of `player_vr` replaces it (docs/players.md).

## Behaviour

**preinit**: emplaces [VRHands](../components/VRHands.md) (both entities null).

**init**:
1. `VRRig::position.y` = `TerrainGenerator::surfaceHeight(0, 0)` when there is a generator (the play area starts on the ground at the origin).
2. Without `VRInput` or with `VRInput::enabled` false (no headset, `vr_mode=0`): stops here, no hands.
3. Loads `./resources/models/box.gltf` (stops if missing) and creates the two hands: `Transform` (scale 0), `ModelRenderable` (blue left, red right), `RigidBody` kinematic box of 8 cm.

**tick** (nothing without `VRInput` or while `session_running` is false):
1. While the session is focused:
   - left stick beyond 0.15, with `VRRig::stick_locomotion` and a valid head pose: moves the rig on the horizontal plane along where the head looks (head forward turned by the rig, flattened), 4 m/s at full stick; then puts the rig's y on the terrain surface;
   - right stick x beyond 0.3: `VRRig::yaw -= x * 1.5 rad/s * dt`;
   - right trigger pressed (its press, `trigger_pressed`) with a valid pose: `spawnBox` of 0.3 m, 20 cm in front of the controller, thrown at 1.5 x the hand's linear velocity (turned to the world).
2. Places each hand entity at its controller pose in the world (rig transform), rotation = rig yaw x pose rotation, scale 0.08 when tracked, 0 when not.

## Parameters

None. Constants: hand size 0.08 m, move speed 4 m/s, turn speed 1.5 rad/s, stick dead zones 0.15 (move) and 0.3 (turn).

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [Transform](../components/Transform.md) | create | init | the two hands |
| [Transform](../components/Transform.md) | write | tick | hands follow the controllers |
| [ModelRenderable](../components/ModelRenderable.md) | create | init, tick | hands; thrown boxes |
| [RigidBody](../components/RigidBody.md) | create | init, tick | kinematic hands; dynamic thrown boxes |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [VRHands](../components/VRHands.md) | create, readwrite | preinit, init, tick | the hand entities |
| [VRRig](../components/VRRig.md) | readwrite | init, tick | play area position and yaw; `stick_locomotion` |
| [VRInput](../components/VRInput.md) | read | init, tick | headset and controller state |
| [ModelManager](../components/ModelManager.md) | readwrite | init, tick | `box.gltf` |
| [TerrainGenerator](../components/TerrainGenerator.md) | read | init, tick | optional, `std::shared_ptr`: ground height |

## Side effects

Creates the two hand entities (never destroyed) and one dynamic box per trigger press; the `RigidBody` system makes their Jolt bodies.

## Order and dependencies

After `PlayerControl`. In `vr_roller`, `VRRoller` runs before it and turns `stick_locomotion` off, so the stick there steers the sphere and VRControl only turns and places the hands in the moved play area (checked by SR.18). Before `RigidBody` and `Physics`. Scenes: base, forest, forest_herds, vegetation_test, animals_test, animals_gait, vr_roller.

## Tests

`tests/unit/base_scene.cpp` (T2.4, list order), `tests/onnx/vr_roller.cpp` (SR.18: VRRoller before VRControl). Not run in a headset by tests.
