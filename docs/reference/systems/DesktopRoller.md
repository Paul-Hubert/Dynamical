# DesktopRoller

| | |
|---|---|
| Class | `dy::RollerPlayerSys` with `Player::Desktop` (`src/view/roller_player.h`, `src/view/roller_player.cpp`) |
| Registered | `src/view/register_view.cpp` — scope Host, needs renderer yes; the same class is also `VRRoller` |
| Params | `world` (int, 0; `vr_roller` gives 1); `stick_speed` (3 m/s: full speed with Shift, 2/3 without); `eye_height` (1.6 m above the floor); `floor_smoothing` (10 /s). The lean params of `VRRoller` are parsed and checked but unused |
| Runs | host pre, after `PlayerControl` (which turns the camera with the right mouse button) and `WorldStepper`; scene `vr_roller` |

## Purpose

The desktop player of `vr_roller`: WASD steer one world's sphere (the wheel in world 1), and the desktop camera rides
on it at eye height.

## Behaviour

- **init**: nothing for the desktop player.
- **tick** (returns without the world or its `SphereAgent` + `Transform` + `RigidBody` entity):
  1. Command (`desktopCommand`), zero without `Input` or `Camera` or while ImGui wants the keyboard: W/S along the
     camera's horizontal forward `(-sin yaw, 0, -cos yaw)`, D/A along `Camera::right()`, normalised, times
     `stick_speed` with SPRINT (Shift), `2/3 stick_speed` without.
  2. `steerSphere(agent, command)` (`goal_speed`, `goal_heading`).
  3. Floor as `VRRoller` (bottom of the sphere, interpolated, snapped on first frame or a jump over 2 m, smoothed).
  4. `Camera::position = (x, floor + eye_height, z)`; yaw and pitch are left to `PlayerControl`.

Note: `PlayerControl` also flies the camera with WASD before this system; the position it gives is overwritten here
each frame.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Worlds` | context | R | `ctx().find` (host) |
| `SphereAgent` | component | W | world `view`, `get`; written by `steerSphere` |
| `Transform` | component | R | world `view`, `get` |
| `RigidBody` | component | R | world `get`: radius |
| `PhysicsPose` | component | R | world `try_get` |
| `WorldStepperState` | context | R | `ctx().find`: alpha |
| `Input` | context | R | `ctx().find`: WASD, Shift |
| `Camera` | context | RW | `ctx().find`: yaw, right (read), position (written) |

## Side effects

- Logs an error from the constructor on invalid lean parameters (shared parsing).

## Interactions

- After `PlayerControl` and `WorldStepper` (checked by SR.18). `SphereView` of world 1 runs with `camera: false`.

## Tests and scenes

SR.18 (`tests/onnx/vr_roller.cpp`).
