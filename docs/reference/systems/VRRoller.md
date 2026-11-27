# VRRoller

| | |
|---|---|
| Class | `dy::RollerPlayerSys` with `Player::VR` (`src/view/roller_player.h`, `src/view/roller_player.cpp`) |
| Registered | `src/view/register_view.cpp` — scope Host, needs renderer yes; the same class is also `DesktopRoller` |
| Params | `world` (int, 0); `deadzone` (0.15): stick dead zone; `stick_speed` (3 m/s at full deflection); `lean_speed` (3 m/s); `lean_range` (0.08 m: lean at which `lean_speed` is reached); `lean_deadzone` (0.01 m); `head_top` ([0, 0.11, 0.09] m in head space: the point whose lean is measured); `floor_smoothing` (10 /s); `eye_height` (1.6, unused by the VR player). `0 < lean_deadzone < lean_range` is required, else an error is logged and 0.01 / 0.08 are used |
| Runs | host pre, after `WorldStepper`, before `VRControl` (which places the hands in the moved play area); scene `vr_roller` |

## Purpose

The VR player whose locomotion is a trained, steered sphere of one world (docs/physical-agents/sphere-roller.md):
the player's command steers the sphere, and the play area stands on the sphere's lowest point.

## Behaviour

- **init**: `VRRig::stick_locomotion = false` (the left stick is the command, `VRControl` must not move the rig with it).
- **tick** (returns without the world or without a `SphereAgent` + `Transform` + `RigidBody` entity in it):
  1. Command (`vrCommand`), zero without a running, focused session with a valid head, or without `VRRig`:
     - A press of A (`hands[right].primary_pressed`) sets the lean origin at the top of the head
       (`head.position + head.rotation * head_top`, stage space) and turns leaning on.
     - Left stick past `deadzone`: direction = stick in the horizontal frame of where the head looks (world space via
       `VRRig::transform()`), speed `stick_speed * (deflection - deadzone) / (1 - deadzone)`.
     - Otherwise, once leaning: the horizontal offset of the head top from the origin, speed
       `leanSpeed(distance, lean_deadzone, lean_range, lean_speed)` (0 under the dead zone, logarithmic, capped),
       direction turned to the world with the play area.
  2. `steerSphere(agent, command)`: `SphereAgent::goal_speed` = horizontal speed, `goal_heading` = its angle when
     non-zero.
  3. Floor: sphere position (`PhysicsPose` mixed by `WorldStepperState::alpha`) minus its radius; snaps on the first
     frame or when off by more than 2 m (respawn), else smoothed exponentially at `floor_smoothing`.
  4. `VRRig::position = (x, floor, z)`. The rig's yaw stays the player's (right stick through `VRControl`).

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Worlds` | context | R | `ctx().find` (host) |
| `SphereAgent` | component | W | world `view`, `get`; `goal_speed`, `goal_heading` written by `steerSphere` |
| `Transform` | component | R | world `view`, `get` |
| `RigidBody` | component | R | world `view`, `get`: radius |
| `PhysicsPose` | component | R | world `try_get` |
| `WorldStepperState` | context | R | `ctx().find`: alpha |
| `VRInput` | context | R | `ctx().find`: session, head, stick, A |
| `VRRig` | context | RW | `ctx().find`: `stick_locomotion` (init), `transform()`, `position` |

## Side effects

- Logs an error from the constructor on invalid lean parameters.

## Interactions

- `WorldStepper` before (poses), `VRControl` after (hands in the moved play area, right stick turn). The world's
  `Policy` drives the sphere toward the goal on the next ticks.

## Tests and scenes

SR.18 (order and params in `vr_roller`), SR.19 and SR.20 (`tests/onnx/vr_roller.cpp`: the shipped policy follows
commands such as this system gives, and reaches `lean_speed` 4). `leanSpeed` / `steerSphere` are in
`src/logic/agents/sphere_roller.cpp` (`tests/unit/sphere_roller.cpp`).
