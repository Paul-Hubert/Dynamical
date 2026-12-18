---
title: "BodyDrives"
kind: system
generated: tools/gen_reference.py
class: "BodyDrivesSys"
scope: "Host"
---
# BodyDrives

Owns one Jolt SixDOFConstraint with force-limited velocity motors per `BodyDrive`, and each physics step sets its target velocities to bring the body to its pose relative to the anchor.

| | |
|---|---|
| Kind | system |
| Class | `BodyDrivesSys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/logic/player/player_systems.h:168`](../../../src/logic/player/player_systems.h#L168), [`src/logic/player/body_drive.cpp:90`](../../../src/logic/player/body_drive.cpp#L90), [`src/logic/player/body_drive.cpp:111`](../../../src/logic/player/body_drive.cpp#L111), [`src/logic/player/body_drive.cpp:122`](../../../src/logic/player/body_drive.cpp#L122), [`src/logic/player/body_drive.cpp:212`](../../../src/logic/player/body_drive.cpp#L212), [`src/logic/player/body_drive.cpp:15`](../../../src/logic/player/body_drive.cpp#L15) |

## Functionality

Its `tick` is empty; the work is in its `FixedSteps::before` step (src/logic/player/body_drive.cpp:122). It keeps a private map entity -> motor (constraint, anchor, rotate).

For every `BodyDrive` + `RigidBody`: the drive is ready when its body exists, is `Dynamic`, and the anchor (if not null) has a body. An existing motor whose drive is no longer ready, or whose `anchor` or `rotate` changed, is dropped. A new motor is a `SixDOFConstraint` in `LocalToBodyCOM` space between the anchor (its origin, i.e. minus its shape's centre of mass; or `Body::sFixedToWorld` with no anchor) and the body's centre of mass, every axis free, velocity motors on the three translations and, with `rotate`, the three rotations.

Every step: force limit `max_force` and torque limit `max_torque` per axis. `error` = anchor origin + anchor rotation x `position` - body centre of mass; target velocity = anchor rotation x `velocity` x max(1 - |error|, 0) + error x `gain` / h (Unity's Hand.JointMove), set in the constraint space. With `rotate`, the rotation error to anchor rotation x `rotation` as axis x angle gives `angular_error` and the target angular velocity = feed forward x max(1 - angle, 0) + error x `angular_gain` / h, set in the body's frame. `driven` = true, both bodies are activated. The motor is solved with the contacts, so a hand stops on a wall and the anchor gets the reaction.

Motors of entities that lost `BodyDrive` or `RigidBody` are dropped at the end of the step; `on_destroy<BodyDrive>` and `on_destroy<RigidBody>` listeners drop the motor of the entity and every motor anchored on it, setting `driven` false when the component remains.

## Lifecycle

### `preinit`

Caches PhysicsWorld; connects on_destroy<BodyDrive> and on_destroy<RigidBody>; adds its step.

### `tick`

Nothing.

### `finish`

Disconnects, removes its step, removes every constraint.

## Expected behaviour

- Exactly one constraint per ready BodyDrive; none for bodies that are not dynamic.
- BodyDrive::driven is true only while a motor exists; error and angular_error are refreshed every step.
- Destroying an anchor's body removes the motors anchored on it.
- A hand follows its controller in position and rotation (PLAYER.4) and stops on a wall (PLAYER.9).

## Ordering

Step order: after `VRHands`, `Grab` and `Hold`, which write the drive targets in their own steps. Frame order: before `RigidBody` and `Physics`. Used by `player_fps`, `player_vr`, `player_horse`, `player_deer`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`BodyDrive`](../components/BodyDrive.md) | **RW** (readwrite) | view, try_get, on_destroy | targets and limits read; error, angular_error, driven written |
| [`RigidBody`](../components/RigidBody.md) | **R** (read) | view, try_get, all_of, on_destroy | body ids of the driven body and the anchor, motion type |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **RW** (readwrite) | find, emplace | `physicsWorld(reg)` (src/physics/physics_world.h:139) in preinit, emplaced with the default config when absent; Jolt body interface (positions, rotations, activation) and constraints are used through it |
| [`FixedSteps`](../components/FixedSteps.md) | **RW** (readwrite) | find, emplace | `fixedSteps(reg)` (src/physics/physics_sys.cpp:71): pushes its step onto `before` in preinit, `remove(this)` in finish |

## Side effects

- Adds and removes Jolt SixDOFConstraints; sets their motor targets and limits
- Activates bodies

## Scenes

| Scene | Lane |
|---|---|
| `player_deer` | host.pre |
| `player_fps` | host.pre |
| `player_horse` | host.pre |
| `player_vr` | host.pre |

## Tests

- PLAYER.4, PLAYER.8, PLAYER.9 tests/unit/player.cpp

## See also

- [docs/players.md](../../players.md)

