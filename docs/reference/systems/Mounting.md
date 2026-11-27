# Mounting

| | |
|---|---|
| Class | `dy::MountingSys` (`src/logic/player/mount.h`, `src/logic/player/mount.cpp`) |
| Registered | `src/logic/player/mount.cpp` (`registerMounts`) — scope Host, needs renderer no |
| Params | none |
| Runs | host pre, after the input systems and `LookTurn`, before `MountSteering`, `SteeredWalk` and `PlayerLegs` (which must see `limp`) |

## Purpose

A press of the jump button gets a `Rider` on the `Mountable` its body touches, or off the one it rides. It also gets the
rider off when the animal is gone or the seat is lost.

## Behaviour

- **preinit**: `world = physicsWorld(reg)`; creates the `Mountable`, `MountCollider`, `AnimalSteer` storages.
- **tick**, for each `Rider` + `PlayerLegs` + `Transform`:
  1. `pressed = jump && !was_jump`.
  2. `left_timer` counts down; at 0 the collision group of the animal it got off (`left`) is cleared, so they collide again.
  3. Riding: gone = the animal is invalid or lacks `Mountable` / `Transform`; lost = seated (`blend >= 1`) and the eyes more
     than `lost` (2 m) from saddle + `seat`. Gone or lost: dismount without hop. Pressed: dismount with hop.
  4. Not riding and pressed: `touched()` collides the body shape (at its place and 0.6 m lower, for the legs) within `reach`
     against everything but the player's own bodies; the first hit that is a `MountCollider` whose Mountable has no rider is
     mounted.
- **mount**: `rider.mount`, `blend = 0`, `seat_known = false`; `mountable.rider`; `legs.limp = jump_locked = true`;
  `emplace_or_replace<AnimalSteer>` with the animal's heading (`headingOf`) and speed 0; the animal's collider joins the
  player's collision group (sub group `mount`, no collision with the body or hands).
- **dismount**: clears the mount, `limp = false`, `jump_locked = true`; removes `AnimalSteer`, clears `mountable.rider`, keeps
  the collider in `left` for 0.6 s; with hop: body velocity = smoothed seat velocity + facing * (-hop, 1, 0) (off to the left).

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `PhysicsWorld` | context | RW | ctx |
| `Rider` | component | RW | view |
| `PlayerLegs` | component | RW | view, get |
| `Transform` | component | R | view, try_get |
| `Mountable` | component | RW | try_get, get |
| `MountCollider` | component | R | try_get |
| `AnimalSteer` | component | W | emplace_or_replace, remove |
| `AnimalPose` | component | R | try_get (`saddleOf`) |
| `RigidBody` | component | R | try_get |
| `PlayerCollision` | context | RW | ctx |
| input components | component | R | try_get |

## Side effects

Collision groups of animal colliders; the player body's velocity on a hop.

## Interactions

`SteeredWalk` / `AnimalBotSteer` walk the animal while it has `AnimalSteer`; `HerdSys` releases a steered member;
`RiderSeat` carries the body.

## Tests and scenes

`tests/unit/mount.cpp` MOUNT.2 (gets on), MOUNT.4 (gets off, bumped into again), MOUNT.5 (animal goes away). Scenes
`player_horse`, `player_deer`.
