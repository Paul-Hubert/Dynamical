---
title: "Mounting"
kind: system
generated: tools/gen_reference.py
class: "MountingSys"
scope: "Host"
---
# Mounting

On a press of jump, a Rider gets on the free Mountable its body touches (legs limp, AnimalSteer on the animal) or off the one it rides; also gets off when the animal is gone or the seat is lost.

| | |
|---|---|
| Kind | system |
| Class | `MountingSys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/logic/player/mount.h:107`](../../../src/logic/player/mount.h#L107), [`src/logic/player/mount.cpp:252`](../../../src/logic/player/mount.cpp#L252), [`src/logic/player/mount.cpp:259`](../../../src/logic/player/mount.cpp#L259), [`src/logic/player/mount.cpp:290`](../../../src/logic/player/mount.cpp#L290), [`src/logic/player/mount.cpp:313`](../../../src/logic/player/mount.cpp#L313), [`src/logic/player/mount.cpp:342`](../../../src/logic/player/mount.cpp#L342), [`src/logic/player/mount.cpp:49`](../../../src/logic/player/mount.cpp#L49) |

## Functionality

Each frame (src/logic/player/mount.cpp:342), for every `Rider` + `PlayerLegs` + `Transform`:

1. A press is jump down while `was_jump` was up (`playerInput`).
2. `left_timer` counts down; at 0 the collider of the animal it got off is taken out of the player's collision group (they collide again) and `left` is cleared.
3. **Riding**: off without a hop when the animal is gone (invalid, or no `Mountable`/`Transform`) or lost (seated, `blend` >= 1, and the eyes more than `lost` (2 m) from saddle + `seat`); off with a hop on a press.
4. **On foot**, on a press: `touched()` (src/logic/player/mount.cpp:259) collides the player's capsule, at its place and 0.6 m lower (the legs), with max separation `reach` (0.3 m), ignoring its own group; the first hit that is a `MountCollider` whose `Mountable` has no rider is mounted.

**mount** (src/logic/player/mount.cpp:290): `rider.mount`, `blend` = 0, `seat_known` = false, `Mountable::rider` = player, legs `limp` and `jump_locked` (the press does not also jump). The animal gets `AnimalSteer` (emplace_or_replace) with its current heading (`headingOf`) and speed 0. Its collider body joins the player's group as `mount` (no collision with the rider's body and hands).

**dismount** (src/logic/player/mount.cpp:313): legs no longer limp, `jump_locked`; removes the animal's `AnimalSteer`, clears `Mountable::rider`, remembers the collider in `left` for 0.6 s. With a hop the body's velocity is set to the smoothed seat velocity plus `hop` (1.8 m/s) to the animal's left and 1 m/s up.

## Lifecycle

### `preinit`

Caches PhysicsWorld; creates storages for Mountable, MountCollider, AnimalSteer.

### `tick`

Press detection, getting on and off, collider regrouping.

## Expected behaviour

- A Mountable has at most one rider; Mountable::rider and Rider::mount point at each other while riding.
- While riding, PlayerLegs::limp is true and the animal has an AnimalSteer; after getting off neither holds.
- The press that gets on or off does not jump (jump_locked).
- A jump with no free animal within reach is an ordinary jump (MOUNT.2).
- The rider gets off on its own when the animal is destroyed or moved more than `lost` from it (MOUNT.5).

## Ordering

After the input systems and `LookTurn`, before `MountSteering` (needs Rider::mount), `SteeredWalk` (AnimalSteer), `PlayerLegs` (limp, jump_locked) and `RiderSeat`. Needs `Mountables` to have made colliders on a previous frame. Used by `player_horse`, `player_deer`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Rider`](../components/Rider.md) | **RW** (readwrite) | view | reach, seat, lost, hop, seat_velocity, blend read; mount, was_jump, blend, seat_known, left, left_timer written |
| [`PlayerLegs`](../components/PlayerLegs.md) | **RW** (readwrite) | view, get | group read; limp, jump_locked written |
| [`Transform`](../components/Transform.md) | **R** (read) | view, try_get, get, all_of | player's eyes; animal's rotation (heading) and saddle |
| [`Mountable`](../components/Mountable.md) | **RW** (readwrite) | try_get, get, all_of | rider written; collider read; saddle via saddleOf |
| [`MountCollider`](../components/MountCollider.md) | **R** (read) | try_get | mount of the touched collider |
| [`AnimalSteer`](../components/AnimalSteer.md) | **W** (write) | emplace_or_replace, remove | yaw = heading, speed 0 on mounting; removed on dismount |
| [`AnimalPose`](../components/AnimalPose.md) | **R** (read) | try_get | saddleOf (joint carrying the saddle) |
| [`RigidBody`](../components/RigidBody.md) | **R** (read) | try_get | `playerBodyId()` (src/logic/player/body_drive.cpp:15): the Jolt BodyID of an entity's body (`body`, `created()`) |
| [`ScriptedInput`](../components/ScriptedInput.md) | **R** (read) | try_get | jump; through `playerInput()` (src/logic/player/generic_input.cpp:48): `try_get` of the ScriptedInput, else the active device among MouseKeyboardInput, ControllersInput, VRPlayerInput used last |
| [`MouseKeyboardInput`](../components/MouseKeyboardInput.md) | **R** (read) | try_get | jump (via `playerInput`) |
| [`ControllersInput`](../components/ControllersInput.md) | **R** (read) | try_get | jump (via `playerInput`) |
| [`VRPlayerInput`](../components/VRPlayerInput.md) | **R** (read) | try_get | jump (via `playerInput`) |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **RW** (readwrite) | find, emplace | `physicsWorld(reg)` (src/physics/physics_world.h:139) in preinit, emplaced with the default config when absent; narrow phase shape queries, collision groups and the hop velocity through it |
| [`PlayerCollision`](../components/PlayerCollision.md) | **RW** (readwrite) | find, emplace | `playerCollision(reg)` (src/logic/player/body_drive.cpp:40) emplaces it with its GroupFilterTable on first use; the filter goes into the bodies' CollisionGroup |

## Side effects

- Shape queries
- Changes the collision group of the animal's collider body
- Sets the player body's velocity when hopping off

## Scenes

| Scene | Lane |
|---|---|
| `player_deer` | host.pre |
| `player_horse` | host.pre |

## Tests

- MOUNT.2, MOUNT.4, MOUNT.5 tests/unit/mount.cpp

## See also

- [docs/players.md](../../players.md)

