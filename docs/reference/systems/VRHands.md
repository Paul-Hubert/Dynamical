# VRHands

`VRHandsSys` · [`src/logic/player/vr_player.cpp`](../../../src/logic/player/vr_player.cpp) · scope Host · renderer no · folder [src/logic/player](../folders/src/logic/player/README.md)

Unity's `Hand`: each VR hand is a dynamic rigid body that follows its controller through a `BodyDrive` anchored on the player. This system writes the drive's target from the controller at the physics rate, puts a hand back when it is too far, and passes the legs' forces on to the hands so that standing does not leave them behind.

## Behaviour

**preinit.** Keeps the `PhysicsWorld`, adds its step to `FixedSteps::before`.

**tick.** Nothing.

**fixed step.** For each entity with `Hand`, `BodyDrive` and `Transform`:

1. Skips the hand when its `player` is invalid, has no `VRBody`, `VRTracking` or `PlayerLegs`, or either body is not created.
2. When the player has a group and the hand body has no group filter yet, puts the hand in sub group `left_hand` / `right_hand` of the player's group (it does not collide with the body).
3. When the player is focused, not in `pose_hold`, and the controller pose is valid: `tracked = true`; stores `position = controller - VRBody::head` (from the head, so a re-based head does not move the hands), rotation, velocity, angular velocity, grip, trigger. Otherwise the last trusted state stands.
4. Drive target, turned by the play area's yaw: `anchor = player`; tracked: `position`, `rotation`, `velocity`, `angular_velocity` from the stored state; not yet tracked: `rest` pose, the play area's rotation, zero velocities. The target is relative to the player's body, which is at the head.
5. **Failsafe.** When the hand body is more than `failsafe` (1 m) from `player position + drive.position`, it is set there with the target rotation and velocity = player velocity + drive velocity, angular velocity = drive's; its `PhysicsPose` (when present) has both previous and current pose set; `teleports++` (`Grab` releases what it held without a throw).
6. Adds `legs.applied_force x hand mass / player mass` to the hand body (Unity's ApplyForcesToHands).

`BodyDrives`, later in the same step, turns the target into motor velocities.

**finish.** Removes its step.

## Parameters

None. Per hand: `Hand::failsafe` (1 m), `rest`.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [Hand](../components/Hand.md) | readwrite | fixed | stored controller state, `teleports` |
| [BodyDrive](../components/BodyDrive.md) | write | fixed | anchor and target |
| [Transform](../components/Transform.md) | read | fixed | view filter only |
| [VRBody](../components/VRBody.md) | read | fixed | yaw, head, `pose_hold` |
| [VRTracking](../components/VRTracking.md) | read | fixed | focus, controller state |
| [PlayerLegs](../components/PlayerLegs.md) | read | fixed | group, `applied_force` |
| [RigidBody](../components/RigidBody.md) | read | fixed | body ids |
| [PhysicsPose](../components/PhysicsPose.md) | write | fixed | reset on a teleport |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [PhysicsWorld](../components/PhysicsWorld.md) | read | preinit | bodies |
| [FixedSteps](../components/FixedSteps.md) | readwrite | preinit, finish | its step |
| [PlayerCollision](../components/PlayerCollision.md) | read | fixed | filter of the hand's group |

## Side effects

- Sets the hand bodies' collision group once.
- Teleports a hand body (position, rotation, velocities) when the failsafe trips.
- Adds a force to each hand body every step.

## Order and dependencies

- Fixed step after `PlayerLegs` (needs this step's `applied_force`), before `Grab` (reads `grip`, `teleports`) and `BodyDrives` (reads the target).
- Tick-wise after `VRPlayerInput` and `VRBody`.
- Scenes: `player_vr`.

## Tests

`PLAYER.4` (a hand follows its controller in position and rotation, the body stays), `PLAYER.5` (failsafe), `PLAYER.9` (a hand does not go through a wall) in `tests/unit/player.cpp`.
