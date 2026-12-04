# DesktopRoller

`RollerPlayerSys` (Player::Desktop) · [`src/view/roller_player.cpp`](../../../src/view/roller_player.cpp) · scope Host · renderer yes · folder [src/view](../folders/src/view/README.md)

The desktop player of `vr_roller`: their locomotion is one world's trained, steered sphere, driven with WASD relative to where the camera looks. The camera sits `eye_height` above the sphere's lowest point. The VR player is the same class registered as [VRRoller](VRRoller.md).

## Behaviour

**Constructor**: reads the same parameters as VRRoller (the lean ones are validated and unused here).

**init**: nothing for the desktop player.

**tick** (nothing without `Worlds`, with `world` out of range, or without an entity with `SphereAgent`, `Transform`, `RigidBody` in that world):
1. Command (`desktopCommand`), zero without `Input` or `Camera` or while ImGui wants the keyboard: forward = (-sin yaw, 0, -cos yaw) of the camera, right = `Camera::right()`; W/S/D/A add them; normalised x `stick_speed` x (1 with Shift, 2/3 without).
2. `steerSphere(SphereAgent, command)`.
3. Floor from the sphere's interpolated bottom, as VRRoller (snap on the first frame or a jump over 2 m, else eased at `floor_smoothing`).
4. `Camera::position` = (sphere x, floor + `eye_height`, sphere z). The camera's yaw and pitch stay PlayerControl's (right mouse button).

## Parameters

| Param | Default | Meaning |
|---|---|---|
| `world` | 0 | world whose sphere is ridden |
| `stick_speed` | 3 | m/s with Shift; 2/3 of it without |
| `eye_height` | 1.6 | m of the eyes above the floor |
| `floor_smoothing` | 10 | 1/s |
| `deadzone`, `lean_speed`, `lean_range`, `lean_deadzone`, `head_top` | as VRRoller | read, unused by the desktop player |

## Components

All in the ridden world's registry.

| Component | Access | When | What for |
|---|---|---|---|
| [SphereAgent](../components/SphereAgent.md) | readwrite | tick | steered |
| [Transform](../components/Transform.md) | read | tick | sphere position |
| [RigidBody](../components/RigidBody.md) | read | tick | radius |
| [PhysicsPose](../components/PhysicsPose.md) | read | tick | interpolation |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [Input](../components/Input.md) | read | tick | WASD, Shift |
| [Camera](../components/Camera.md) | readwrite | tick | yaw read, position written |
| [Worlds](../components/Worlds.md) | read | tick | |
| [WorldStepperState](../components/WorldStepperState.md) | read | tick | optional: alpha |

## Side effects

An error log line for invalid lean parameters.

## Order and dependencies

After `PlayerControl` (which turns the camera; its own flying is overwritten by this position) and `WorldStepper`; SR.18 checks both. In vr_roller, `SphereView` on the same world runs with `camera: false`. Scene: vr_roller (world 1, the wheel).

## Tests

`tests/onnx/vr_roller.cpp` (SR.18).
