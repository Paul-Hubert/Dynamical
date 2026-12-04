# RiderSeat

`RiderSeatSys` · [`src/logic/player/mount.cpp`](../../../src/logic/player/mount.cpp) · scope Host · renderer no · folder [src/logic/player](../folders/src/logic/player/README.md)

Keeps a rider's body over the saddle. Once a frame it measures where the saddle is and how it moves (smoothed); at the physics rate it adds a force that carries the body's weight and pulls it to the saddle with a spring that comes in over `settle` and is capped, so the body's acceleration never jumps, getting on or riding.

## Behaviour

**preinit.** Keeps the `PhysicsWorld`, adds its step to `FixedSteps::before`.

**tick.** For each `Rider`:
- Not riding, or the mount is invalid or lacks `Mountable` / `Transform`: `seat_known = false`.
- Otherwise `seat = saddleOf(mount)` (through the joint of its `AnimalPose` when the `Mountable` has one, else its `Transform`). When the seat was known and `dt > 1e-5`, the frame's velocity `(seat - seat_position) / dt`, when under 60 m/s, is blended into `seat_velocity` with a time constant of 0.12 s; a newly known seat starts at zero velocity. `seat_position = seat`, `seat_known = true`.

**fixed step.** For each `Rider` that rides with a known seat and has a dynamic body:
1. `blend = min(blend + h / settle, 1)`.
2. `target = seat_position + (0, seat, 0)`; `pull = (k^2 (target - eyes) + 2k (seat_velocity - velocity)) x smoothstep(blend)` with `k = stiffness` (a critically damped spring), capped at `max_acceleration`.
3. Activates the body and adds `(pull - gravity) x mass`: the weight is carried at once, as the legs carried it.

**finish.** Removes its step.

## Parameters

None. Per rider, on `Rider`: `seat` 0.9 m, `stiffness` 9 /s, `max_acceleration` 40 m/s^2, `settle` 0.5 s.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [Rider](../components/Rider.md) | readwrite | tick, fixed | seat position and velocity; `blend` |
| [Mountable](../components/Mountable.md) | read | tick | saddle |
| [Transform](../components/Transform.md) | read | tick | saddle |
| [AnimalPose](../components/AnimalPose.md) | read | tick | saddle on its joint |
| [RigidBody](../components/RigidBody.md) | read | fixed | the rider's body |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [PhysicsWorld](../components/PhysicsWorld.md) | read | preinit | bodies, gravity |
| [FixedSteps](../components/FixedSteps.md) | readwrite | preinit, finish | its step |

## Side effects

- Adds a force to the rider's Jolt body every physics step while riding.

## Order and dependencies

- Tick after `AnimalAnimation` and `AnimalGait` (the saddle of this frame) and after `Mounting`; before `Physics`.
- Fixed step after `PlayerLegs` (which is limp while riding).
- Scenes: `player_horse`, `player_deer`.

## Tests

`MOUNT.2` (carried up to the saddle without a jolt), `MOUNT.3` (stays on the saddle while the animal walks and runs) in `tests/unit/mount.cpp`.
