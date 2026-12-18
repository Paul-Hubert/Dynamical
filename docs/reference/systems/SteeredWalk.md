---
title: "SteeredWalk"
kind: system
generated: tools/gen_reference.py
class: "SteeredWalkSys"
scope: "Host"
---
# SteeredWalk

Walks kinematic animals that carry an `AnimalSteer` (a rider's heading and speed) over the ground, easing speed and turn, and plays their idle / walk / run clip.

| | |
|---|---|
| Kind | system |
| Class | `SteeredWalkSys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/logic/animals/steer.h:45`](../../../src/logic/animals/steer.h#L45), [`src/logic/animals/steer.cpp:41`](../../../src/logic/animals/steer.cpp#L41), [`src/logic/animals/steer.cpp:56`](../../../src/logic/animals/steer.cpp#L56), [`src/logic/animals/steer.cpp:62`](../../../src/logic/animals/steer.cpp#L62), [`src/logic/animals/gait_scene.cpp:52`](../../../src/logic/animals/gait_scene.cpp#L52) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `response` | float | 2.5 | 1/s: natural frequency of the critically damped spring the speed follows the asked one with |
| `turn` | float | 2.2 | rad/s of turn for an animal one metre long (divided by its length, clamped to 0.6..4 rad/s) |

## Functionality

`preinit` creates the storages it and its neighbours use. `init` (src/logic/animals/steer.cpp:56) picks the ground: the world's `std::shared_ptr<GroundField>`, else a `TerrainField` over the `TerrainGenerator` context variable (CPU marching cubes), else a `PlaneField`.

`tick` (src/logic/animals/steer.cpp:62, dt capped at 0.1 s): every entity with `AnimalSteer` + `Transform` and neither `SteeredWalk` nor `AnimalBotProxy` gets a `SteeredWalk` whose free `AnimalWalker` starts as the animal is (heading of the transform, height, the speed its `HerdAnimal` had).

For every `SteeredWalk` + `Transform`: the length (library entry length x scale) and sole of its species when it has an `Animal` and the `AnimalLibrary` context variable exists. The speed follows the asked one (`AnimalSteer::speed`, 0 when the steer is gone) as a critically damped spring of rate `response`, so its acceleration has no jump either (the rider is not thrown). The yaw rate goes toward `2.5 x` the heading error, limited by `turn / length` (0.6 to 4 rad/s), only while a speed is asked, eased at 6/s; `walker.turn = yaw_rate / speed` (no turn on the spot). `stepWalker` (gait_scene.cpp:52) moves the transform along its heading, on the ground, pitched with it.

With a species: the run is entered when the steer asks to run and the speed passes half the asked speed, left when not asked and the speed falls under 1.25 x the last walk speed asked; the clip is idle, walk above 10 % of the walk clip's speed, or run (else trot) when running; `Animal::play` cross-fades in 0.35 s; the playback rate is 1 for idle, left to `AnimalGait` when it is present, else the speed over the clip's speed clamped to 0.5..1.8. An entity whose steer is gone and whose speed fell under 0.02 m/s loses its `SteeredWalk` (the herd takes it back).

Scene: `player_horse` (after `Mounting`, `MountSteering`, before `AnimalAnimation`, `AnimalGait`).

## Lifecycle

### `preinit`

Creates the storages of AnimalSteer, SteeredWalk, HerdAnimal, AnimalBotProxy, Animal, AnimalGait, Transform.

### `init`

Chooses the ground field.

### `tick`

Starts walks for newly steered animals, steps every walk, picks the clip, removes the walks of halted unsteered animals.

## Expected behaviour

- A steered animal gets a `SteeredWalk`, walks toward the asked heading, and loses it once the steer is removed and it has come to a halt (HERD.2).
- A rider's walk axis steers the animal, run asks for its run, the rider stays on (MOUNT.3).
- Entities with an `AnimalBotProxy` are never walked by it (they are the physical animal's stand-in).

## Ordering

After `MountSteering` (writes `AnimalSteer`), before `AnimalAnimation` and `AnimalGait` (clip and pose of the frame). `HerdSys` lets go of entities with `AnimalSteer` or `SteeredWalk`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`AnimalSteer`](../components/AnimalSteer.md) | **R** (read) | view, try_get | heading, speed, run asked |
| [`Transform`](../components/Transform.md) | **RW** (readwrite) | view, get | starting pose; moved by `stepWalker` |
| [`SteeredWalk`](../components/SteeredWalk.md) | **RW** (readwrite) | view, emplace, remove | the walk state of each steered animal |
| [`AnimalBotProxy`](../components/AnimalBotProxy.md) | **R** (read) | view | excluded: proxies are steered by AnimalBotSteer |
| [`HerdAnimal`](../components/HerdAnimal.md) | **R** (read) | try_get | the starting speed |
| [`Animal`](../components/Animal.md) | **RW** (readwrite) | try_get | species read; `play` and `rate` written |
| [`AnimalGait`](../components/AnimalGait.md) | **R** (read) | all_of | with it the procedural walk sets the clip rate |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`AnimalLibrary`](../components/AnimalLibrary.md) | **RW** (readwrite) | find | entries (length) and `species(index)`, which loads and caches a species on first use (only when the library already exists: `find`, never emplaced) |
| [`GroundField`](../components/GroundField.md) | **R** (read) | find | `std::shared_ptr<GroundField>`, the ground walked on |
| [`TerrainGenerator`](../components/TerrainGenerator.md) | **R** (read) | find | `std::shared_ptr<TerrainGenerator>`: a TerrainField when there is no ground field |

## Side effects

- May load species files through `AnimalLibrary::species`.

## Scenes

| Scene | Lane |
|---|---|
| `player_horse` | host.pre |

## Tests

- HERD.2 tests/unit/animals.cpp
- MOUNT.* tests/unit/mount.cpp

## See also

- [docs/players.md](../../players.md)
- [docs/animals.md](../../animals.md)

