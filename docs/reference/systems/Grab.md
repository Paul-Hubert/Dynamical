---
title: "Grab"
kind: system
generated: tools/gen_reference.py
class: "GrabSys"
scope: "Host"
---
# Grab

Unity's Grabber and Thrower: while a hand's grip is held, locks it with a Jolt FixedConstraint to what it touches (a body or the world), and on release throws a body with the player's and controller's velocity.

| | |
|---|---|
| Kind | system |
| Class | `GrabSys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/logic/player/player_systems.h:118`](../../../src/logic/player/player_systems.h#L118), [`src/logic/player/grab.cpp:65`](../../../src/logic/player/grab.cpp#L65), [`src/logic/player/grab.cpp:71`](../../../src/logic/player/grab.cpp#L71), [`src/logic/player/grab.cpp:102`](../../../src/logic/player/grab.cpp#L102), [`src/logic/player/grab.cpp:171`](../../../src/logic/player/grab.cpp#L171), [`src/logic/player/grab.cpp:215`](../../../src/logic/player/grab.cpp#L215), [`src/logic/player/grab.cpp:234`](../../../src/logic/player/grab.cpp#L234) |

## Functionality

Its `tick` is empty; the work is in its `FixedSteps::before` step (src/logic/player/grab.cpp:71). The system keeps a private map hand -> grip (constraint, body id, entity, teleport count) and a list of delayed regroupings.

For every `Hand` + `Grabber`: `grabbing = grip > grip_threshold` (0.5). An existing grip is released when the grip is let go (thrown) or when `Hand::teleports` changed since it was made (the failsafe moved the hand: not thrown). If grabbing and nothing grabbed, `grab()` runs.

**grab** (src/logic/player/grab.cpp:102): needs the hand's body and the player's group (`PlayerLegs::group`). It collides the hand's shape with the world (`CollideShape`, max separation `touch` = 2 cm), skipping sensors and bodies of the same player except those held by its other hand (`held_left`/`held_right`/`held_both`), sorts hits deepest first, skips entities with `Ungrabbable`, and locks the first one with a `FixedConstraint` at the contact point (world space, priority 1000, 40 velocity and 8 position steps so the 10000 N hand motor does not pull it apart). `grabbed` and `object` are set; a dynamic body that is an entity gets a `Grabbed` (with the hand on its side) and is put in the player's group as held by that hand / both (`regroup`). A static body or the terrain holds the hand: the drive then pulls the player (climbing).

**release** (src/logic/player/grab.cpp:171): removes the constraint, clears `grabbed`/`object`, clears the hand from `Grabbed`; when no hand holds it, `Grabbed` is removed and the body's group is cleared `collision_delay` (0.1 s) later, unless by then it is grabbed or `Held` again; otherwise it is regrouped. Thrown: a dynamic body gets the player body's velocity plus the controller's velocity (turned by the play area) x `velocity_multiplier`, its angular velocity x `angular_velocity_multiplier`.

An `on_destroy<RigidBody>` listener removes the grips of a destroyed hand or object without throwing.

## Lifecycle

### `preinit`

Caches PhysicsWorld; connects on_destroy<RigidBody>; adds its step to FixedSteps::before.

### `tick`

Nothing.

### `finish`

Disconnects, removes its step, removes every grip constraint.

## Expected behaviour

- A hand holds at most one grip; the constraint exists exactly while Grabber::grabbed is true.
- Bodies of the same player (its body, its other hand) are never grabbed, except what the other hand holds.
- Released bodies collide with the hand again collision_delay seconds later.
- A thrown body leaves with the player's velocity plus the controller's (PLAYER.7).

## Ordering

Step order: after `VRHands` (grip, teleports of this step), before `BodyDrives`. Used by `player_vr`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Hand`](../components/Hand.md) | **R** (read) | view, try_get, all_of, get | grip, teleports, side, player, velocity |
| [`Grabber`](../components/Grabber.md) | **RW** (readwrite) | view, try_get | thresholds read; grabbing, grabbed, object written |
| [`Grabbed`](../components/Grabbed.md) | **RW** (readwrite) | emplace, try_get, remove, all_of | get_or_emplace on what a hand holds; hands[side] set / cleared |
| [`Held`](../components/Held.md) | **R** (read) | all_of | an object held by an FPS hold is not ungrouped |
| [`Ungrabbable`](../components/Ungrabbable.md) | **R** (read) | all_of | skipped |
| [`PlayerLegs`](../components/PlayerLegs.md) | **R** (read) | try_get | the player's group (groupOf) |
| [`VRBody`](../components/VRBody.md) | **R** (read) | try_get | play-area rotation for the throw |
| [`RigidBody`](../components/RigidBody.md) | **R** (read) | try_get, on_destroy | body ids; `bodyEntity` validates hits; on_destroy drops grips |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **RW** (readwrite) | find, emplace | `physicsWorld(reg)` (src/physics/physics_world.h:139) in preinit, emplaced with the default config when absent; Jolt body interface, narrow phase shape queries and constraints are used through it |
| [`FixedSteps`](../components/FixedSteps.md) | **RW** (readwrite) | find, emplace | `fixedSteps(reg)` (src/physics/physics_sys.cpp:71): pushes its step onto `before` in preinit, `remove(this)` in finish |
| [`PlayerCollision`](../components/PlayerCollision.md) | **RW** (readwrite) | find, emplace | `playerCollision(reg)` (src/logic/player/body_drive.cpp:40) emplaces it with its GroupFilterTable on first use; the filter goes into the bodies' CollisionGroup |

## Side effects

- Adds and removes Jolt FixedConstraints
- Changes collision groups of grabbed bodies
- Sets the velocity of thrown bodies
- Shape queries at the physics rate

## Scenes

| Scene | Lane |
|---|---|
| `player_vr` | host.pre |

## Tests

- PLAYER.7 tests/unit/player.cpp (grab, carry, throw, grabbing the ground)

## See also

- [docs/players.md](../../players.md)

