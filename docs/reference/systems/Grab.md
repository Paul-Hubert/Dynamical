# Grab

| | |
|---|---|
| Class | `dy::GrabSys` (`src/logic/player/player_systems.h`, `src/logic/player/grab.cpp`) |
| Registered | `src/logic/player/player_body.cpp` (`registerPlayer`) — scope Host, needs renderer no |
| Params | none |
| Runs | host pre; `tick` is empty, the work is a `FixedSteps::before` step, after `VRHands` (grip, teleports) |

## Purpose

Unity's Grabber and Thrower: while a hand's grip is held, what the hand touches is locked to it where they touch (a dynamic
body, a static one or the terrain: then the player pulls itself). Let go, a dynamic body leaves with the player's velocity
plus the controller's.

## Behaviour

- **preinit**: `world = physicsWorld(reg)`; connects `on_destroy<RigidBody>`; registers `step`. **finish**: disconnects,
  removes the step, removes every grip constraint.
- **step(h)**: `time += h`. For each `Hand` + `Grabber`:
  1. `grabbing = hand.grip > grip_threshold`.
  2. An existing grip whose hand was teleported (failsafe) is released without a throw; one whose grip is let go is
     released with a throw.
  3. `grabbing && !grabbed`: `grab()`.
  Then pending regroups whose time has come: objects no longer `Grabbed` nor `Held` get their collision group cleared.
- **grab**: needs the hand body and the player's group (`PlayerLegs::group`). `CollideShape` of the hand shape with
  `mMaxSeparationDistance = touch` (0.02 m), filtered by `Grabbable` (not sensors, not the player's own bodies except what the
  other hand holds), hits sorted deepest first. The first hit that is not the hand and not `Ungrabbable` gets a world space
  `FixedConstraint` at the contact point (priority 1000, 40 velocity and 8 position steps, so the 10000 N hand motor does not
  pull it apart). `grabbed = true`, `object` = its entity (null for a body without entity). A dynamic entity gets
  `Grabbed::hands[side]` and its collision sub group (`held_left`, `held_right`, `held_both`) so hand and object do not
  collide.
- **release**: removes the constraint, clears `grabbed` / `object`; updates `Grabbed` (removed when no hand left, and a
  regroup scheduled after `collision_delay`); when thrown and the body is dynamic: velocity = (player velocity + play area
  rotation x hand velocity) x `velocity_multiplier`, angular velocity x `angular_velocity_multiplier`.
- **on_destroy RigidBody**: a destroyed hand or object drops its grips (nothing thrown).

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `PhysicsWorld` | context | RW | ctx |
| `FixedSteps` | context | RW | ctx |
| `Hand` | component | R | view, get |
| `Grabber` | component | RW | view, try_get |
| `Grabbed` | component | RW | get_or_emplace, try_get, remove |
| `Held` | component | R | all_of |
| `Ungrabbable` | tag | R | all_of |
| `PlayerLegs` | component | R | try_get (group) |
| `VRBody` | component | R | try_get (throw) |
| `RigidBody` | component | R | try_get, on_destroy |
| `PlayerCollision` | context | RW | ctx |

## Side effects

Jolt `FixedConstraint`s added and removed; collision groups of grabbed bodies set and later cleared; velocities of thrown
bodies.

## Interactions

After `VRHands`; `BodyDrives` keeps driving the hand, so what is held is carried by the motor.

## Tests and scenes

`tests/unit/player.cpp` PLAYER.7 (grabs the box it touches, carries it, throws it). Scene `player_vr`.
