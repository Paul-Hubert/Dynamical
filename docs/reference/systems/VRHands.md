# VRHands

| | |
|---|---|
| Class | `dy::VRHandsSys` (`src/logic/player/player_systems.h`, `src/logic/player/vr_player.cpp`) |
| Registered | `src/logic/player/player_body.cpp` (`registerPlayer`) — scope Host, needs renderer no |
| Params | none |
| Runs | host pre; `tick` is empty, the work is a `FixedSteps::before` step. Listed after `PlayerLegs` (it reads that step's `applied_force`) and before `Grab` and `BodyDrives` (they read the hand state and the drive targets) |

## Purpose

Unity's Hand: each hand is a rigid body that follows its controller through a `BodyDrive` anchored on the player; it is put
back when too far; it gets its share of the legs' forces so standing does not drag it down.

## Behaviour

- **preinit**: `world = physicsWorld(reg)`; registers `step(h)` in `FixedSteps::before`. **finish** removes it.
- **step(h)**, for each entity with `Hand`, `BodyDrive`, `Transform`:
  1. Skips when the player is gone, lacks `VRBody`, `VRTracking` or `PlayerLegs`, or either body is not created.
  2. Once the player has a group, a hand without a collision group gets the player's group with sub group `left_hand` /
     `right_hand` (hand and body do not collide).
  3. When focused, not in `pose_hold` and the controller pose valid: copies the controller into `Hand` (position relative to
     the head so a re-based head does not move the hands, rotation, velocities, grip, trigger) and sets `tracked`.
  4. Drive targets, turned by the play area: tracked: position, rotation, velocity, angular velocity of the controller;
     untracked: `rest` with zero velocities. `drive.anchor = player`.
  5. Failsafe: if the body is more than `failsafe` (1 m) from `player position + drive.position`, it is set there with the
     drive rotation, velocity = player velocity + feed forward, its `PhysicsPose` reset, `teleports++` (Grab releases what
     it held without throwing).
  6. Adds `legs.applied_force * hand_mass / player_mass` to the hand.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `PhysicsWorld` | context | RW | ctx |
| `FixedSteps` | context | RW | ctx |
| `Hand` | component | RW | view |
| `BodyDrive` | component | RW | view |
| `Transform` | component | R | view (filter) |
| `VRBody`, `VRTracking`, `PlayerLegs` | component | R | try_get on the player |
| `PhysicsPose` | component | W | try_get |
| `RigidBody` | component | R | try_get |
| `PlayerCollision` | context | RW | ctx |

## Side effects

Teleports a hand body past the failsafe; forces on hand bodies; collision sub groups of hand bodies.

## Interactions

`VRPlayerInput` / `VRBody` before; `BodyDrives` turns the targets into motor velocities; `Grab` reads `grip`, `teleports`,
`velocity`.

## Tests and scenes

`tests/unit/player.cpp` PLAYER.4 (follows position and rotation), PLAYER.5 (failsafe), PLAYER.7, PLAYER.9 (a hand does not go
through a wall). Scene `player_vr`.
