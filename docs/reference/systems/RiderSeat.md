---
title: "RiderSeat"
kind: system
generated: tools/gen_reference.py
class: "RiderSeatSys"
scope: "Host"
---
# RiderSeat

Holds a rider's body over the saddle with a force that cancels gravity and pulls toward the saddle like a critically damped spring, eased in over `settle` and capped at `max_acceleration`.

| | |
|---|---|
| Kind | system |
| Class | `RiderSeatSys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/logic/player/mount.h:135`](../../../src/logic/player/mount.h#L135), [`src/logic/player/mount.cpp:416`](../../../src/logic/player/mount.cpp#L416), [`src/logic/player/mount.cpp:421`](../../../src/logic/player/mount.cpp#L421), [`src/logic/player/mount.cpp:442`](../../../src/logic/player/mount.cpp#L442), [`src/logic/player/mount.cpp:474`](../../../src/logic/player/mount.cpp#L474), [`src/logic/player/mount.cpp:49`](../../../src/logic/player/mount.cpp#L49) |

## Functionality

**Frame tick** (src/logic/player/mount.cpp:421), for every `Rider`: without a valid mount (with `Mountable` and `Transform`) `seat_known` = false. Otherwise the saddle position of this frame (`saddleOf`: the joint of the `AnimalPose` that carries it, else the Transform's saddle point) is stored in `seat_position`; its velocity (finite difference, ignored over 60 m/s) is low-passed into `seat_velocity` with a 0.12 s time constant (reset to 0 on the first frame).

**Physics step** (in `FixedSteps::before`, src/logic/player/mount.cpp:442), for each rider with a mount and a known seat and a dynamic body: `blend` += h / `settle` (up to 1). Target = seat + (0, `seat`, 0). Pull = (k^2 x (target - eyes) + 2k x (seat_velocity - velocity)) x smoothstep(blend), k = `stiffness` (9 1/s), its length capped at `max_acceleration` (40 m/s^2). The body is activated and gets the force (pull - gravity) x mass: the weight is carried at once, the pull comes in smoothly. The legs are limp meanwhile (Mounting), so this is the only support. The force does not act on the animal.

## Lifecycle

### `preinit`

Caches PhysicsWorld; adds its step to FixedSteps::before.

### `tick`

Saddle position and smoothed velocity.

### `finish`

Removes its step.

## Expected behaviour

- The seat's acceleration on the body never exceeds max_acceleration besides cancelling gravity.
- The rider reaches the saddle within 2 cm and stays within about 12 cm at a walk (MOUNT.2, MOUNT.3).
- Rider::blend goes from 0 to 1 over `settle` seconds of physics.

## Ordering

Frame: after `AnimalAnimation` and `AnimalGait` (saddle of this frame) and `Mounting`. Step order: after `PlayerLegs`. Before `Physics`. Used by `player_horse`, `player_deer`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Rider`](../components/Rider.md) | **RW** (readwrite) | view | mount, seat, stiffness, max_acceleration, settle read; seat_position, seat_velocity, seat_known, blend written |
| [`Mountable`](../components/Mountable.md) | **R** (read) | all_of, get | saddleOf: saddle, joint, joint_local |
| [`Transform`](../components/Transform.md) | **R** (read) | all_of, get | saddleOf |
| [`AnimalPose`](../components/AnimalPose.md) | **R** (read) | try_get | saddleOf: world matrix of the carrying joint |
| [`RigidBody`](../components/RigidBody.md) | **R** (read) | try_get | `playerBodyId()` (src/logic/player/body_drive.cpp:15): the Jolt BodyID of an entity's body (`body`, `created()`) |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **RW** (readwrite) | find, emplace | `physicsWorld(reg)` (src/physics/physics_world.h:139) in preinit, emplaced with the default config when absent; gravity, body position, velocity and mass, forces |
| [`FixedSteps`](../components/FixedSteps.md) | **RW** (readwrite) | find, emplace | `fixedSteps(reg)` (src/physics/physics_sys.cpp:71): pushes its step onto `before` in preinit, `remove(this)` in finish |

## Side effects

- Adds forces to and activates rider bodies at the physics rate

## Scenes

| Scene | Lane |
|---|---|
| `player_deer` | host.pre |
| `player_horse` | host.pre |

## Tests

- MOUNT.2, MOUNT.3 tests/unit/mount.cpp

## See also

- [docs/players.md](../../players.md)

