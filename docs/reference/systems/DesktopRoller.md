---
title: "DesktopRoller"
kind: system
generated: tools/gen_reference.py
class: "RollerPlayerSys"
scope: "Host"
---
# DesktopRoller
The desktop player rides a world's trained sphere: WASD relative to the camera steers it, and the desktop camera sits `eye_height` above the sphere's top.
| | |
|---|---|
| Kind | system |
| Class | `RollerPlayerSys` |
| Scope | Host |
| Needs renderer | yes |
| Sources | [`src/view/roller_player.h:32`](../../../src/view/roller_player.h#L32), [`src/view/roller_player.cpp:21`](../../../src/view/roller_player.cpp#L21), [`src/view/roller_player.cpp:85`](../../../src/view/roller_player.cpp#L85), [`src/view/roller_player.cpp:104`](../../../src/view/roller_player.cpp#L104) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `world` | int | 0 | World whose sphere is ridden (`vr_roller` passes 1). |
| `stick_speed` | float | 3.0 | m/s with shift; 2/3 of it without. |
| `eye_height` | float | 1.6 | Eyes above the floor (m). |
| `floor_smoothing` | float | 10.0 | 1/s, easing of the floor height. |
| `deadzone, lean_speed, lean_range, lean_deadzone, head_top` |  | as VRRoller | Read and validated but unused by the desktop player. |

## Functionality

`RollerPlayerSys` (`src/view/roller_player.cpp`) is registered twice: `VRRoller` (`Player::VR`) and `DesktopRoller` (`Player::Desktop`), each normally on its own world (a player whose locomotion is one world's trained, steered sphere; docs/physical-agents/sphere-roller.md). The constructor reads the params and, when `lean_deadzone`/`lean_range` are not `0 < deadzone < range`, logs an error and uses 0.01/0.08.

`tick` (`roller_player.cpp:104`): takes the first entity of world `world` with `SphereAgent`, `Transform`, `RigidBody` (returns if the world or sphere is missing) and calls `steerSphere(agent, command)`, which writes `goal_speed` (horizontal speed of the command) and `goal_heading` (when moving) on the agent; the trained policy in the world then rolls the sphere toward that goal on the next ticks. It then computes the player's **floor**: the bottom of the sphere (centre interpolated with `WorldStepperState::alpha` from `PhysicsPose`, minus `half_extent.x`), snapped on the first frame or after a jump of more than 2 m (respawn), else eased with `1 - exp(-floor_smoothing dt)` so bumps do not shake the view.

**Desktop specifics.** The command (`desktopCommand`, `roller_player.cpp:85`) is zero when `Input` or `Camera` is missing or ImGui wants the keyboard; otherwise W/S/D/A add the camera's horizontal forward (`-sin yaw, 0, -cos yaw`) and `right()`; the normalized sum times `stick_speed`, times 2/3 unless SPRINT (shift) is held. PlayerControl still turns the camera (right mouse), this system only sets its position: (sphere x, floor + `eye_height`, sphere z). `init` does nothing for the desktop player.

## Lifecycle

### `tick`

WASD command -> `steerSphere`; places the desktop camera on the sphere.

## Expected behaviour

- WASD alone gives 2/3 of `stick_speed`, with shift the full speed.
- The camera position (not its orientation) is overwritten every frame.

## Ordering

After `PlayerControl` (it overrides the camera position but keeps the look) and `WorldStepper`. Only in `vr_roller` (world 1).

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`SphereAgent`](../components/SphereAgent.md) | **RW** (readwrite) | view, get | World: `goal_speed`, `goal_heading` via `steerSphere`. |
| [`Transform`](../components/Transform.md) | **R** (read) | view, get | World: sphere position. |
| [`RigidBody`](../components/RigidBody.md) | **R** (read) | view, get | World: radius. |
| [`PhysicsPose`](../components/PhysicsPose.md) | **R** (read) | try_get | World: interpolation. |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Worlds`](../components/Worlds.md) | **R** (read) | find | The ridden world. |
| [`WorldStepperState`](../components/WorldStepperState.md) | **R** (read) | find | `alpha`. |
| [`Input`](../components/Input.md) | **R** (read) | find | FORWARD/BACKWARD/LEFT/RIGHT/SPRINT bits. |
| [`Camera`](../components/Camera.md) | **RW** (readwrite) | find | Yaw and `right()` read; position written. |

## Side effects

- Logs an error on invalid lean parameters.

## Scenes

| Scene | Lane |
|---|---|
| `vr_roller` | host.pre |

## Tests

- SR.18 (`tests/onnx/vr_roller.cpp`)

## See also

- [docs/physical-agents/sphere-roller.md](../../../docs/physical-agents/sphere-roller.md)

