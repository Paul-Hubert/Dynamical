# RiderSeat

| | |
|---|---|
| Class | `dy::RiderSeatSys` (`src/logic/player/mount.h`, `src/logic/player/mount.cpp`) |
| Registered | `src/logic/player/mount.cpp` (`registerMounts`) — scope Host, needs renderer no |
| Params | none |
| Runs | host pre, after `AnimalAnimation` and `AnimalGait` (the saddle of this frame), before `Physics`; the force is a `FixedSteps::before` step |

## Purpose

Holds a riding player's body over the saddle with a spring-damper force that comes in over `Rider::settle` and is capped at
`max_acceleration`: no jolt getting on or riding.

## Behaviour

- **preinit**: `world = physicsWorld(reg)`; registers `step`. **finish** removes it.
- **tick(dt)**, for each `Rider`: no valid mount with `Mountable` + `Transform`: `seat_known = false`. Else the saddle
  (`saddleOf`: the joint of `AnimalPose` carrying it, or the Transform) is the new `seat_position`; its velocity over the frame
  (ignored above 60 m/s, a teleport) is smoothed into `seat_velocity` with a 0.12 s time constant; reset to 0 when the seat
  was not known.
- **step(h)**, for riders with a known seat and a dynamic body: `blend += h / settle` (to 1). Pull = `(k² (target - eyes) + 2k
  (seat_velocity - velocity)) * smoothstep(blend)` with `k = stiffness`, `target = seat + (0, seat, 0)`, capped in length at
  `max_acceleration`. Force `(pull - gravity) * mass`: the weight is carried at once, as the legs did.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `PhysicsWorld` | context | RW | ctx |
| `FixedSteps` | context | RW | ctx |
| `Rider` | component | RW | view |
| `Mountable` | component | R | get |
| `Transform` | component | R | get |
| `AnimalPose` | component | R | try_get |
| `RigidBody` | component | R | try_get |

## Side effects

Jolt forces on the rider body at the physics rate.

## Interactions

`Mounting` resets `blend` and reads it for "lost"; `PlayerLegs` is limp while riding.

## Tests and scenes

`tests/unit/mount.cpp` MOUNT.2 (carried up without a jolt), MOUNT.3. Scenes `player_horse`, `player_deer`.
