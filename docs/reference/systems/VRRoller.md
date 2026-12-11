---
title: "VRRoller"
kind: system
generated: tools/gen_reference.py
class: "RollerPlayerSys"
scope: "Host"
---
# VRRoller
The VR player rides a world's trained sphere: left stick or head lean (after pressing A) steers it, and the VR play area is placed on the sphere's top.
| | |
|---|---|
| Kind | system |
| Class | `RollerPlayerSys` |
| Scope | Host |
| Needs renderer | yes |
| Sources | [`src/view/roller_player.h:32`](../../../src/view/roller_player.h#L32), [`src/view/roller_player.cpp:21`](../../../src/view/roller_player.cpp#L21), [`src/view/roller_player.cpp:41`](../../../src/view/roller_player.cpp#L41), [`src/view/roller_player.cpp:46`](../../../src/view/roller_player.cpp#L46), [`src/view/roller_player.cpp:104`](../../../src/view/roller_player.cpp#L104) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `world` | int | 0 | World whose sphere is ridden. |
| `deadzone` | float | 0.15 | Stick dead zone. |
| `stick_speed` | float | 3.0 | m/s at full stick (training's top target speed). |
| `lean_speed` | float | 3.0 | m/s at full lean. |
| `lean_range` | float | 0.08 | m of head offset giving full lean speed. |
| `lean_deadzone` | float | 0.01 | m of head offset ignored. |
| `head_top` | vec3 | [0, 0.11, 0.09] | Top of the head in OpenXR view space (over the neck's yaw axis). |
| `eye_height` | float | 1.6 | Unused by the VR player. |
| `floor_smoothing` | float | 10.0 | 1/s, easing of the floor height. |

## Functionality

`RollerPlayerSys` (`src/view/roller_player.cpp`) is registered twice: `VRRoller` (`Player::VR`) and `DesktopRoller` (`Player::Desktop`), each normally on its own world (a player whose locomotion is one world's trained, steered sphere; docs/physical-agents/sphere-roller.md). The constructor reads the params and, when `lean_deadzone`/`lean_range` are not `0 < deadzone < range`, logs an error and uses 0.01/0.08.

`tick` (`roller_player.cpp:104`): takes the first entity of world `world` with `SphereAgent`, `Transform`, `RigidBody` (returns if the world or sphere is missing) and calls `steerSphere(agent, command)`, which writes `goal_speed` (horizontal speed of the command) and `goal_heading` (when moving) on the agent; the trained policy in the world then rolls the sphere toward that goal on the next ticks. It then computes the player's **floor**: the bottom of the sphere (centre interpolated with `WorldStepperState::alpha` from `PhysicsPose`, minus `half_extent.x`), snapped on the first frame or after a jump of more than 2 m (respawn), else eased with `1 - exp(-floor_smoothing dt)` so bumps do not shake the view.

**VR specifics.** `init` (`roller_player.cpp:41`) sets `VRRig::stick_locomotion = false` so VRControl no longer moves the play area with the left stick. The command (`vrCommand`, `roller_player.cpp:46`) is zero unless `VRInput` has a running, focused session with a valid head pose and `VRRig` exists. A press of A (`primary_pressed` of the right controller) stores the lean origin: the top of the head (`head.position + head.rotation * head_top`, stage space) and enables leaning. With the left stick beyond `deadzone`: direction = stick along the head's horizontal forward/right turned into the world by the rig, speed `stick_speed * (deflection - deadzone) / (1 - deadzone)`. With the stick at rest and leaning: the horizontal offset of the head top from the origin gives the direction (turned by the rig) and `leanSpeed(offset, lean_deadzone, lean_range, lean_speed)` the speed (0 inside the dead zone, logarithmic, `lean_speed` from `lean_range` on).

After steering, `VRRig::position` = (sphere x, floor, sphere z); the rig yaw stays the player's (right stick, VRControl).

## Lifecycle

### `init`

Turns off VRControl's stick locomotion.

### `tick`

VR command -> `steerSphere`; places the play area on the sphere.

## Expected behaviour

- Without a focused VR session the command is zero and the sphere is asked to stop.
- Leaning does nothing until A has been pressed once.
- The rig's y follows the sphere's top smoothly, snapping after a > 2 m jump.

## Ordering

After `WorldStepper` (this frame's poses) and before `VRControl`, which places the hands in the moved play area. Only in `vr_roller` (world 0).

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`SphereAgent`](../components/SphereAgent.md) | **RW** (readwrite) | view, get | World: `goal_speed` and `goal_heading` written by `steerSphere`. |
| [`Transform`](../components/Transform.md) | **R** (read) | view, get | World: sphere position. |
| [`RigidBody`](../components/RigidBody.md) | **R** (read) | view, get | World: `half_extent.x` (radius). |
| [`PhysicsPose`](../components/PhysicsPose.md) | **R** (read) | try_get | World: interpolation of the sphere position. |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Worlds`](../components/Worlds.md) | **R** (read) | find | The ridden world. |
| [`WorldStepperState`](../components/WorldStepperState.md) | **R** (read) | find | `alpha`. |
| [`VRInput`](../components/VRInput.md) | **R** (read) | find | Session state, head pose, left thumbstick, A press. |
| [`VRRig`](../components/VRRig.md) | **RW** (readwrite) | find | `stick_locomotion` set false at init; `transform()` read; `position` written. |

## Side effects

- Logs an error on invalid lean parameters.

## Scenes

| Scene | Lane |
|---|---|
| `vr_roller` | host.pre |

## Tests

- SR.18, SR.19, SR.20 (`tests/onnx/vr_roller.cpp`)

## See also

- [docs/physical-agents/sphere-roller.md](../../../docs/physical-agents/sphere-roller.md)

