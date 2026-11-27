# Mountables

| | |
|---|---|
| Class | `dy::MountablesSys` (`src/logic/player/mount.h`, `src/logic/player/mount.cpp`) |
| Registered | `src/logic/player/mount.cpp` (`registerMounts`, called by `registerPlayer`) — scope Host, needs renderer no |
| Params | `species` (string or list of strings, `["horse"]`): library ids that can be ridden; `range` (float, 40): m, a rider this close gives the animal a collider; `walk` (float, 2): rider walk speed in speeds of the walk clip; `run` (float, 2.4): rider run speed in speeds of the run clip |
| Runs | host pre, after `AnimalAnimation` / `AnimalGait` (pose of the frame) and before `RigidBody` (which builds the collider bodies it emplaces) |

## Purpose

Makes animals rideable: gives each `Animal` (kinematic library animals) or `AnimalBotProxy` (the physical animal of a world) of
the listed species a `Mountable` measured on the species' skin, and a kinematic box on its trunk to bump into while a `Rider`
is near.

## Behaviour

- **preinit**: creates the storages it uses (so views exist before any entity), connects `on_destroy<Mountable>` (destroys the
  collider entity of a removed Mountable). **finish** disconnects.
- **shape(species)** (cached per species): loads the species geometry (`AnimalLibrary::loadGeometry`; a failure logs a warning
  and marks the species unwanted). The saddle z is 60 % of the way from the hind to the fore hips, read from `analyseGait` of
  the walk clip when valid, else ±0.2 length around the middle. Saddle height = highest skin vertex in a band (6 % length)
  near the mid line, at least 0.2 height else 0.75 height. The joint carrying the saddle = the joint with the most skin weight
  near the top of that band (`joint_local` through the inverse bind). Trunk box: half width from the skin at that band
  (clamped 0.08 m .. 0.6 width), from 0.1 length behind the hind hips to 0.1 in front of the fore. `walk_speed = walk x walk
  clip speed` (or 0.6 length), `run_speed = max(run x run (or trot) clip speed, 1.6 walk)`. Logs the result.
- **tick**:
  1. Each `Animal` without `Mountable` or `AnimalSkin` of a wanted species gets the shape's `Mountable`.
  2. Each `AnimalBotProxy` without `Mountable` of a wanted species gets it too, with the joint dropped when the proxy has no
     `AnimalPose`, and speeds from the proxy (`walk_speed`, `max(top_speed, walk_speed)`): what its policy was trained for.
  3. A Mountable is "near" when it has a rider or any `Rider` is within `range`. Near without a collider: a new entity with
     `Transform`, `MountCollider`, `Ungrabbable` and a kinematic box `RigidBody` (half extent x scale, friction 0.4). Far with
     one: the collider entity is destroyed. A stale collider handle is cleared.
  4. Every collider is moved to the trunk centre with the animal's rotation (the kinematic body follows its `Transform`).

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `AnimalLibrary` | context | RW | ctx (`animalLibrary`: emplaced and loaded when missing) |
| `Animal` | component | R | view |
| `AnimalSkin` | tag | R | view exclude |
| `AnimalBotProxy` | component | R | view |
| `AnimalPose` | component | R | all_of |
| `Mountable` | component | RW | emplace, view, get, on_destroy |
| `Rider` | component | R | view |
| `Transform` | component | RW | view, get, emplace |
| `MountCollider` | component | W | emplace |
| `Ungrabbable` | tag | W | emplace |
| `RigidBody` | component | W | emplace |

## Side effects

Creates and destroys collider entities (their Jolt bodies through `RigidBody`); reads geometry files of the library once per
species; info and warning logs.

## Interactions

`Mounting` finds animals through `MountCollider`; `RiderSeat` reads the saddle; `AnimalBotSteer` makes the proxies.

## Tests and scenes

`tests/unit/mount.cpp` MOUNT.2 to MOUNT.5. Scenes `player_horse`, `player_deer`; `tools/ride_video.py`.
