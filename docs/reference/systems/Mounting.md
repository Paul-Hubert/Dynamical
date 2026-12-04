# Mounting

`MountingSys` · [`src/logic/player/mount.cpp`](../../../src/logic/player/mount.cpp) · scope Host · renderer no · folder [src/logic/player](../folders/src/logic/player/README.md)

Getting on and off. A press of the jump button gets a `Rider` on the `Mountable` its body touches: the legs go limp and the animal gets an `AnimalSteer`. On an animal, a press gets it off with a hop to the left. It also gets off when the animal is gone or the seat is lost.

## Behaviour

**preinit.** Keeps the `PhysicsWorld`; creates the storages of `Mountable`, `MountCollider`, `AnimalSteer`.

**tick.** For each entity with `Rider`, `PlayerLegs` and `Transform`:

1. Jump through `playerInput()`; pressed = held now and not at `was_jump`; `was_jump` updated.
2. **Collider just left.** `left_timer -= dt`; at 0 the collision group of the `left` collider is cleared (player and animal collide again) and `left` reset.
3. **Riding.** `gone` = the mount is invalid or lacks `Mountable` or `Transform`. `lost` = seated (`blend >= 1`) and the eyes are more than `lost` (2 m) from saddle + `seat`. Gone or lost: get off without a hop. Else pressed: get off with a hop.
4. **Not riding,** pressed: looks for a touched mountable; found: get on.

**Touched.** The player's body shape is collided at its place and 0.6 m lower (where the legs would be), `reach` of separation allowed, ignoring sensors and the player's own bodies. Hits are sorted deepest first; the first whose entity has a `MountCollider` pointing to a valid `Mountable` without a rider is the animal.

**Get on.** `Rider::mount`, `blend = 0`, `seat_known = false`; `Mountable::rider = player`; `PlayerLegs::limp = true` and `jump_locked = true` (the press does not jump). `AnimalSteer` emplaced or replaced on the animal with `yaw = headingOf(rotation)`, `speed = 0`. The animal's collider is put in sub group `mount` of the player's group (the rider passes through it). `left` is cleared when it was this collider.

**Get off.** `mount` cleared; legs not limp, `jump_locked = true`. When the animal is valid: `AnimalSteer` removed, `Mountable::rider` cleared, `left = collider`, `left_timer = 0.6` s. With a hop: player velocity = `seat_velocity + rotation(heading) x (-hop, 1, 0)`, to the animal's left.

## Parameters

None. Per rider, on `Rider`: `reach` 0.3 m, `seat` 0.9 m, `lost` 2 m, `hop` 1.8 m/s.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [Rider](../components/Rider.md) | readwrite | tick | state of the ride |
| [PlayerLegs](../components/PlayerLegs.md) | readwrite | tick | group read; `limp`, `jump_locked` |
| [Transform](../components/Transform.md) | read | tick | eyes; the animal's heading and saddle |
| [Mountable](../components/Mountable.md) | readwrite | tick | `rider`; `collider` read |
| [MountCollider](../components/MountCollider.md) | read | tick | touched body to animal |
| [AnimalPose](../components/AnimalPose.md) | read | tick | `saddleOf` |
| [AnimalSteer](../components/AnimalSteer.md) | create, remove | tick | the animal is steered while ridden |
| [RigidBody](../components/RigidBody.md) | read | tick | body ids |
| [ScriptedInput](../components/ScriptedInput.md), [MouseKeyboardInput](../components/MouseKeyboardInput.md), [ControllersInput](../components/ControllersInput.md), [VRPlayerInput](../components/VRPlayerInput.md) | read | tick | jump |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [PhysicsWorld](../components/PhysicsWorld.md) | read | preinit | narrow phase, bodies |
| [PlayerCollision](../components/PlayerCollision.md) | read | tick | filter, groups |

## Side effects

- Shape queries on presses.
- Changes and clears the collision group of animal colliders.
- Sets the player's velocity on a hop.

## Order and dependencies

- After the input systems and `LookTurn`; before `MountSteering` and `PlayerLegs` (it sets `limp` and `jump_locked` before the legs' step).
- Needs `Mountables` to have made the colliders (a frame earlier is enough).
- `SteeredWalk` / `AnimalBotSteer` act on the `AnimalSteer` it adds; `HerdSys` lets go of a steered member.
- Scenes: `player_horse`, `player_deer`.

## Tests

`MOUNT.2` (jump against an animal gets on; away from one it is a jump), `MOUNT.4` (jump gets off beside it, the animal is no longer steered and is bumped into again), `MOUNT.5` (the animal goes away: back on its legs) in `tests/unit/mount.cpp`.
