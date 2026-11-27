# BodyDrives

| | |
|---|---|
| Class | `dy::BodyDrivesSys` (`src/logic/player/player_systems.h`, `src/logic/player/body_drive.cpp`) |
| Registered | `src/logic/player/player_body.cpp` (`registerPlayer`) — scope Host, needs renderer no |
| Params | none |
| Runs | host pre; `tick` empty, a `FixedSteps::before` step that must come after the steps that write drive targets (`VRHands`, `Hold`), so it is listed after them and before `RigidBody` / `Physics` |

## Purpose

Turns every `BodyDrive` (VR hands, held bodies) into a Jolt `SixDOFConstraint` between the anchor body (or the world) and the
driven body, with all axes free and velocity motors on the translation (and rotation unless `rotate` is false). This is
Unity's ConfigurableJoint drive as the hand uses it: a damper so large that the drive is a velocity one.

## Behaviour

- **preinit**: `world = physicsWorld(reg)`; connects `on_destroy<BodyDrive>` and `on_destroy<RigidBody>`; registers `step`.
- **step(h)**, for each `BodyDrive` + `RigidBody`:
  1. Ready when the body exists, its motion is Dynamic, and the anchor (if not null) has a body. An existing motor whose
     anchor or `rotate` changed, or that is not ready, is dropped.
  2. Missing motor: a `SixDOFConstraint` in `LocalToBodyCOM` space, frame 1 at the anchor's origin (minus its centre of
     mass offset) or the world origin, frame 2 at the body's centre of mass, every axis free; translation motors (and
     rotation motors) in Velocity state; added to the physics system.
  3. Force / torque limits from `max_force` / `max_torque` every step.
  4. Linear: `error = origin + frame * position - centre`; target velocity `frame * velocity * max(1 - |error|, 0) + error *
     gain / h`, given in the anchor's frame.
  5. Angular (when `rotate`): the shortest turn from the body's rotation to `frame * rotation`; `angular_error` = its angle;
     target `frame * angular_velocity * max(1 - angle, 0) + axis * angle * angular_gain / h`, given in the body's frame.
  6. `driven = true`; activates body and anchor.
  7. Motors whose entity lost `BodyDrive` or `RigidBody` are dropped (`driven = false` when the component remains).
- **on_destroy**: a destroyed `BodyDrive` drops its motor; a destroyed `RigidBody` drops its motor and every motor anchored on
  it.
- **finish**: disconnects, removes the step and all constraints.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `PhysicsWorld` | context | RW | ctx |
| `FixedSteps` | context | RW | ctx |
| `BodyDrive` | component | RW | view, try_get, on_destroy |
| `RigidBody` | component | R | view, try_get, on_destroy |

## Side effects

Jolt `SixDOFConstraint`s created, updated and removed; bodies activated every step.

## Interactions

`VRHands` and `Hold` write targets before it; `Hold` reads `error` / `driven` to break a stuck hold.

## Tests and scenes

`tests/unit/player.cpp` PLAYER.4 (motor sign conventions, follows in position and rotation), PLAYER.7, PLAYER.8, PLAYER.9.
Scenes `player_*`.
