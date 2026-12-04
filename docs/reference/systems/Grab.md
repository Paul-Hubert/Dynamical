# Grab

`GrabSys` · [`src/logic/player/grab.cpp`](../../../src/logic/player/grab.cpp) · scope Host · renderer no · folder [src/logic/player](../folders/src/logic/player/README.md)

Unity's `Grabber` and `Thrower` on a VR hand: while the grip is held, the hand is locked where it touches whatever it touches, with a Jolt fixed constraint. A dynamic body is then carried; a static one (the ground, a wall) holds the hand, so the player pulls itself. When the grip opens, a body leaves with the player's and the controller's velocity.

## Behaviour

**preinit.** Keeps the `PhysicsWorld`; connects to `on_destroy<RigidBody>`; adds its step to `FixedSteps::before`.

**tick.** Nothing.

**fixed step.** Adds `h` to its own clock, then for each entity with `Hand` and `Grabber`:

1. `grabbing = Hand::grip > grip_threshold`.
2. When the hand holds a grip: if the hand's `teleports` changed since the grab (the `VRHands` failsafe moved it), the grip is released without a throw; else if the grip is no longer held, it is released with a throw.
3. When `grabbing` and nothing is grabbed, tries to grab (every step while the grip stays closed on nothing):
   - needs the hand body and its player's `PlayerLegs::group` (non-zero);
   - collides the hand's shape with the world, `touch` (0.02 m) of separation allowed, filtered: not sensors, not the player's own bodies except what one of its hands already holds (`held_left`, `held_right`, `held_both`); hits are sorted deepest first;
   - the first hit that is not the hand itself and not an `Ungrabbable` entity gets a `JPH::FixedConstraint` in world space at the contact point, with constraint priority 1000, 40 velocity steps and 8 position steps (the hand's motor pulls up to 10000 N on 1.5 kg);
   - `grabbed = true`, `object` = its entity (null for a body without one); when it is a dynamic entity, `Grabbed::hands[side]` is set (component emplaced if missing) and its collision group becomes `held_left`, `held_right` or `held_both` of the player.
4. Pending regroups whose time has come: the object's collision group is cleared, unless it is held again (`Grabbed` or `Held`).

**Release.** Removes the constraint, clears `grabbed` and `object`. For a still valid object whose body is the one gripped: clears its side in `Grabbed`; when no hand is left, removes `Grabbed` and schedules a regroup `collision_delay` (0.1 s) later, otherwise recomputes the held sub group. Thrown, when the body is dynamic and the player has a `VRBody`: linear velocity = player body velocity + `rotation(VRBody::yaw) x Hand::velocity`, times `velocity_multiplier`; angular velocity = the body's own times `angular_velocity_multiplier`.

**on_destroy\<RigidBody\>.** A destroyed hand, or a destroyed held object: the grip's constraint is removed and the hand's `grabbed`/`object` cleared. Nothing is thrown and `Grabbed` is not touched.

**finish.** Disconnects, removes its step, removes every constraint.

## Parameters

None. Per hand, on `Grabber`: `grip_threshold` 0.5, `touch` 0.02 m, `velocity_multiplier` 1, `angular_velocity_multiplier` 1, `collision_delay` 0.1 s.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [Hand](../components/Hand.md) | read | fixed | grip, teleports, side, player, controller velocity |
| [Grabber](../components/Grabber.md) | readwrite | fixed, signal | settings; `grabbing`, `grabbed`, `object` |
| [Grabbed](../components/Grabbed.md) | create, readwrite, remove | fixed | which hands hold an entity |
| [Ungrabbable](../components/Ungrabbable.md) | read | fixed | not grabbed |
| [Held](../components/Held.md) | read | fixed | keeps its group at regroup |
| [PlayerLegs](../components/PlayerLegs.md) | read | fixed | the player's group |
| [VRBody](../components/VRBody.md) | read | fixed | yaw for the throw |
| [RigidBody](../components/RigidBody.md) | read, observe | preinit, fixed, signal | body ids; destroy signal |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [PhysicsWorld](../components/PhysicsWorld.md) | read | preinit | bodies, narrow phase, constraints |
| [FixedSteps](../components/FixedSteps.md) | readwrite | preinit, finish | its step |
| [PlayerCollision](../components/PlayerCollision.md) | read | fixed | filter and groups |

## Side effects

- Adds and removes `JPH::FixedConstraint`s.
- Changes the collision group of grabbed bodies; clears it after the delay.
- Sets the velocities of a thrown body.

## Order and dependencies

- Fixed step after `VRHands` (grip and teleports of this step), before `BodyDrives`.
- Needs `PlayerLegs` (the group) on the hand's player.
- Scenes: `player_vr`.

## Tests

`PLAYER.7` in `tests/unit/player.cpp`: a hand grabs the box it touches while the grip is held, carries it, throws it with the controller's velocity.
