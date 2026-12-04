# VRRoller

`RollerPlayerSys` (Player::VR) · [`src/view/roller_player.cpp`](../../../src/view/roller_player.cpp) · scope Host · renderer yes · folder [src/view](../folders/src/view/README.md)

The VR player of `vr_roller` (docs/physical-agents/sphere-roller.md): their locomotion is one world's trained, steered sphere. They steer it with the left stick or by leaning, and the play area stands on the sphere's lowest point. The same class registered as [DesktopRoller](DesktopRoller.md) is the desktop player.

## Behaviour

**Constructor**: reads the parameters. If not `0 < lean_deadzone < lean_range`, logs an error and uses 0.01 and 0.08.

**init**: `VRRig::stick_locomotion = false` (when there is a VRRig), so VRControl no longer moves the play area with the stick.

**tick** (nothing without `Worlds`, with `world` out of range, or without an entity with `SphereAgent`, `Transform`, `RigidBody` in that world):
1. Command (`vrCommand`), zero without `VRInput`, a running and focused session, a valid head pose and a `VRRig`:
   - A pressed this frame (`hands[right].primary_pressed`): the lean origin becomes the top of the head (head position + head rotation x `head_top`, stage space); leaning is on from then.
   - Left stick deflection (capped at 1) beyond `deadzone`: direction = head forward (turned by the rig, flattened) x stick.y + right x stick.x; speed = `stick_speed` x (deflection - deadzone) / (1 - deadzone).
   - Otherwise, when leaning: the horizontal offset of the top of the head from the origin, turned to the world by the rig; speed = `leanSpeed(offset, lean_deadzone, lean_range, lean_speed)` (0 within the dead zone, logarithmic between, `lean_speed` from `lean_range` on).
2. `steerSphere(SphereAgent, command)`: `goal_heading` (when the speed is over 1e-4) and `goal_speed`.
3. The sphere's position (interpolated with `WorldStepperState::alpha` when it has a `PhysicsPose`); bottom = y - radius. The floor snaps to it on the first frame or when it jumps by more than 2 m (a respawn), else eases at `floor_smoothing`.
4. `VRRig::position` = (sphere x, floor, sphere z). The rig's yaw stays the player's (VRControl's right stick).

## Parameters

| Param | Default | Meaning |
|---|---|---|
| `world` | 0 | world whose sphere is ridden |
| `deadzone` | 0.15 | stick dead zone |
| `stick_speed` | 3 | m/s at full stick (training's top target speed) |
| `lean_speed` | 3 | m/s at full lean |
| `lean_range` | 0.08 | m of lean for full speed |
| `lean_deadzone` | 0.01 | m of lean ignored |
| `head_top` | [0, 0.11, 0.09] | top of the head in head space (OpenXR view: y up, -z forward), over the neck's yaw axis |
| `eye_height` | 1.6 | unused by VRRoller (desktop only) |
| `floor_smoothing` | 10 | 1/s |

## Components

All in the ridden world's registry.

| Component | Access | When | What for |
|---|---|---|---|
| [SphereAgent](../components/SphereAgent.md) | readwrite | tick | steered: goal heading and speed |
| [Transform](../components/Transform.md) | read | tick | sphere position |
| [RigidBody](../components/RigidBody.md) | read | tick | radius |
| [PhysicsPose](../components/PhysicsPose.md) | read | tick | interpolation |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [VRRig](../components/VRRig.md) | readwrite | init, tick | stick locomotion off; position on the sphere; transform for the command |
| [VRInput](../components/VRInput.md) | read | tick | head, left stick, A |
| [Worlds](../components/Worlds.md) | read | tick | |
| [WorldStepperState](../components/WorldStepperState.md) | read | tick | optional: alpha |

## Side effects

An error log line for invalid lean parameters.

## Order and dependencies

After `WorldStepper` (this frame's poses), before `VRControl` (which places the hands in the moved play area). Both checked by SR.18. Scene: vr_roller (world 0, `lean_speed` and `lean_range` from scene variables).

## Tests

`tests/onnx/vr_roller.cpp`: SR.18 (order and params in the scene, lean variables reach it). `leanSpeed` is covered in `tests/unit/sphere_roller.cpp`; SR.19 and SR.20 drive the shipped policy through `steerSphere` with player-like commands. Not run in a headset.
