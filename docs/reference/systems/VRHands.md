---
title: "VRHands"
kind: system
generated: tools/gen_reference.py
class: "VRHandsSys"
scope: "Host"
---
# VRHands

At the physics rate, turns each VR hand's last trusted controller state into its `BodyDrive` target, teleports a hand too far from its target, and passes the legs' forces on to the hands.

| | |
|---|---|
| Kind | system |
| Class | `VRHandsSys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/logic/player/player_systems.h:103`](../../../src/logic/player/player_systems.h#L103), [`src/logic/player/vr_player.cpp:116`](../../../src/logic/player/vr_player.cpp#L116), [`src/logic/player/vr_player.cpp:121`](../../../src/logic/player/vr_player.cpp#L121), [`src/logic/player/vr_player.cpp:189`](../../../src/logic/player/vr_player.cpp#L189) |

## Functionality

Its `tick` is empty; everything happens in the step it adds to `FixedSteps::before` (src/logic/player/vr_player.cpp:121). For every entity with `Hand`, `BodyDrive` and `Transform` whose player is valid and has `VRBody`, `VRTracking` and `PlayerLegs`, and whose own and player's bodies exist:

1. **Collision group**: once the player has a group (`PlayerLegs::group`) and the hand body none, the hand gets sub group `left_hand` or `right_hand` (does not collide with the player's body nor what it holds).
2. **Controller**: when focused, not on pose hold and the controller pose is valid, the `Hand` stores it: position relative to `VRBody::head`, rotation, velocity, angular velocity, grip, trigger; `tracked` = true. Otherwise the last trusted values stand.
3. **Target**: `BodyDrive::anchor` = the player; tracked: position, rotation, velocity, angular velocity are the stored ones turned by the play-area yaw (`VRBody::rotation()`); untracked: the `rest` pose and no velocity.
4. **Failsafe**: if the hand's body is more than `Hand::failsafe` (1 m) from player position + drive position, it is teleported there (`SetPositionAndRotation`), given the player's velocity plus the drive's, its `PhysicsPose` reset to the target, and `Hand::teleports` incremented (Grab then lets go).
5. **Legs' forces** (Unity's ApplyForcesToHands): the hand gets `PlayerLegs::applied_force x hand mass / player mass` so the drive does not have to carry it along.

## Lifecycle

### `preinit`

Caches PhysicsWorld; adds its step to FixedSteps::before.

### `tick`

Nothing.

### `finish`

Removes its step from FixedSteps.

## Expected behaviour

- A hand never stays more than failsafe metres from its target after a step; each teleport increments Hand::teleports (PLAYER.5).
- Before the controller is ever tracked, the hand is driven to its rest pose.
- While VRBody::pose_hold the drive target keeps the last trusted controller state.

## Ordering

Step order: after `PlayerLegs` (applied_force of this step) and before `Grab` and `BodyDrives` (which reads the target in the same step). Frame order: after `VRBody`. Used by `player_vr`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Hand`](../components/Hand.md) | **RW** (readwrite) | view | player, side, rest, failsafe read; tracked, position, rotation, velocity, angular_velocity, grip, trigger, teleports written |
| [`BodyDrive`](../components/BodyDrive.md) | **W** (write) | view | anchor, position, rotation, velocity, angular_velocity |
| [`Transform`](../components/Transform.md) | **R** (read) | view | view filter only |
| [`VRBody`](../components/VRBody.md) | **R** (read) | try_get | of the player: head, pose_hold, rotation() |
| [`VRTracking`](../components/VRTracking.md) | **R** (read) | try_get | of the player: focused, hands[side] |
| [`PlayerLegs`](../components/PlayerLegs.md) | **R** (read) | try_get | of the player: group, applied_force |
| [`PhysicsPose`](../components/PhysicsPose.md) | **W** (write) | try_get | reset to the target on teleport |
| [`RigidBody`](../components/RigidBody.md) | **R** (read) | try_get | `playerBodyId()` (src/logic/player/body_drive.cpp:15): the Jolt BodyID of an entity's body (`body`, `created()`) |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **RW** (readwrite) | find, emplace | `physicsWorld(reg)` (src/physics/physics_world.h:139) in preinit, emplaced with the default config when absent; body positions, velocities, masses, collision groups, teleports and forces through its body interface |
| [`FixedSteps`](../components/FixedSteps.md) | **RW** (readwrite) | find, emplace | `fixedSteps(reg)` (src/physics/physics_sys.cpp:71): pushes its step onto `before` in preinit, `remove(this)` in finish |
| [`PlayerCollision`](../components/PlayerCollision.md) | **RW** (readwrite) | find, emplace | `playerCollision(reg)` (src/logic/player/body_drive.cpp:40) emplaces it with its GroupFilterTable on first use; the filter goes into the bodies' CollisionGroup |

## Side effects

- Teleports hand bodies and sets their velocities (failsafe)
- Adds forces to hand bodies
- Sets hand bodies' collision groups

## Scenes

| Scene | Lane |
|---|---|
| `player_vr` | host.pre |

## Tests

- PLAYER.4, PLAYER.5, PLAYER.9 tests/unit/player.cpp

## See also

- [docs/players.md](../../players.md)

