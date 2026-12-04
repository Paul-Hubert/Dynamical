# BodyDrives

`BodyDrivesSys` · [`src/logic/player/body_drive.cpp`](../../../src/logic/player/body_drive.cpp) · scope Host · renderer no · folder [src/logic/player](../folders/src/logic/player/README.md)

Owns the physics of every `BodyDrive`: one Jolt `SixDOFConstraint` with velocity motors between the anchor body (or the world) and the driven body, after Unity's `ConfigurableJoint` drives as the hand uses them (no spring, a damper so large the drive is a velocity one). VR hands and held objects are both this.

## Behaviour

**preinit.** Keeps the `PhysicsWorld`; connects to `on_destroy<BodyDrive>` and `on_destroy<RigidBody>`; adds its step to `FixedSteps::before`.

**tick.** Nothing.

**fixed step.** For each entity with `BodyDrive` and `RigidBody`:

1. Ready when its body is created, its `RigidBody::motion` is dynamic, and the anchor (when not null) has a body. A motor whose anchor or `rotate` changed, or that is no longer ready, is removed. Not ready: skipped.
2. No motor yet: a `SixDOFConstraintSettings` in `LocalToBodyCOM` space, frame 1 at the anchor's origin (minus its shape's centre of mass; `Body::sFixedToWorld` when the anchor is null), frame 2 at the driven body's centre of mass; all six axes free; velocity motors on the three translations and, when `rotate`, on the three rotations. Added to the physics system.
3. Each step: force limit `max_force` per translation axis, torque limit `max_torque` per rotation axis.
4. Linear target: `error = anchor origin + anchor rotation x position - centre of mass`; velocity = `anchor rotation x velocity x max(1 - |error|, 0) + error x gain / h`, given in the anchor's frame (`SetTargetVelocityCS`).
5. Angular target, when `rotate`: the turn from the body's rotation to `anchor rotation x rotation` as axis x angle; `angular_error` = angle; velocity = `anchor rotation x angular_velocity x max(1 - angle, 0) + error x angular_gain / h`, given in the body's own frame (`SetTargetAngularVelocityCS`).
6. `driven = true`; activates the body and its anchor.
7. Finally removes the motors of entities that are gone or lost `BodyDrive` or `RigidBody`.

The feed forward fades as the error grows to 1 m (or 1 rad): far off, the drive only closes the error.

**Removing a motor** removes the constraint and sets `driven = false` when the component is still there.

**on_destroy\<BodyDrive\>.** Removes that entity's motor. **on_destroy\<RigidBody\>.** Removes that entity's motor and every motor anchored on it.

**finish.** Disconnects, removes its step and every constraint.

## Parameters

None. Per drive: `gain` 0.607, `angular_gain` 0.183, `max_force` 10000 N, `max_torque` 10000 N m, `rotate` true.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [BodyDrive](../components/BodyDrive.md) | readwrite, observe | preinit, fixed, signal | target and limits; writes `error`, `angular_error`, `driven` |
| [RigidBody](../components/RigidBody.md) | read, observe | preinit, fixed, signal | body ids and motion; destroy signal |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [PhysicsWorld](../components/PhysicsWorld.md) | read | preinit | bodies, constraints |
| [FixedSteps](../components/FixedSteps.md) | readwrite | preinit, finish | its step |

## Side effects

- Adds, updates and removes `JPH::SixDOFConstraint`s; activates bodies every step. The anchor takes the motors' reaction (a held box weighs on the player).

## Order and dependencies

- Fixed step after whatever writes targets this step: `VRHands`, `Hold`.
- Before `RigidBody` and `Physics` in the scene list.
- Scenes: `player_fps`, `player_vr`, `player_horse`, `player_deer`.

## Tests

`PLAYER.4` (signs of the motors: a hand follows its controller in position and rotation), `PLAYER.5`, `PLAYER.7`, `PLAYER.8`, `PLAYER.9` in `tests/unit/player.cpp`.
