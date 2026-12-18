---
title: "Mountables"
kind: system
generated: tools/gen_reference.py
class: "MountablesSys"
scope: "Host"
---
# Mountables

Gives the animals of the listed species a `Mountable` measured once per species on its skin (saddle, carrying joint, trunk box, speeds), and a kinematic collider body while a rider is around.

| | |
|---|---|
| Kind | system |
| Class | `MountablesSys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/logic/player/mount.h:82`](../../../src/logic/player/mount.h#L82), [`src/logic/player/mount.cpp:65`](../../../src/logic/player/mount.cpp#L65), [`src/logic/player/mount.cpp:78`](../../../src/logic/player/mount.cpp#L78), [`src/logic/player/mount.cpp:90`](../../../src/logic/player/mount.cpp#L90), [`src/logic/player/mount.cpp:95`](../../../src/logic/player/mount.cpp#L95), [`src/logic/player/mount.cpp:171`](../../../src/logic/player/mount.cpp#L171), [`src/logic/player/mount.cpp:244`](../../../src/logic/player/mount.cpp#L244) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `species` | string \| [string] | ["horse"] | ids of the library's species that can be ridden |
| `range` | float | 40 | metres: a Mountable within this distance of a Rider (or ridden) gets its kinematic collider |
| `walk` | float | 2 | walk speed asked of a kinematic animal = this x its walk clip's speed |
| `run` | float | 2.4 | run speed = this x its run (or trot) clip's speed, at least 1.6 x the walk speed |

## Functionality

**Measuring a species** (`shape()`, src/logic/player/mount.cpp:95, cached per species index): loads the skinned geometry from the animal library (`AnimalLibrary::loadGeometry`; a failure logs a warning and the species is not mountable). The hips are taken from `analyseGait` on its walk clip when valid (and at least 10 % of the length apart), else +-0.2 length around the middle. The saddle's z is 60 % of the way from the hind to the fore hips; its height is the highest skin vertex within a band (6 % of the length) and near the spine (30 % of the width), or 0.75 x height if implausible. The joint with the largest skin weight over the top of that band is the one that carries the saddle (`joint`, `joint_local` = saddle in its bind frame). The trunk box spans the hips +-10 % of the length, its half width the widest skin in the band, its centre at 0.74 x saddle height. Speeds: `walk x` walk clip speed (or 0.6 x length), `run x` run (or trot) clip speed, at least 1.6 x walk. Logs the result.

**Each frame** (src/logic/player/mount.cpp:171):

1. `Animal` entities without `Mountable` or `AnimalSkin` whose species id is listed get the species' `Mountable`. `AnimalBotProxy` entities of a listed species get it too, with the joint dropped if the proxy has no `AnimalPose`, and the speeds of its policy (`walk_speed`, max(`top_speed`, walk)).
2. For every `Mountable` + `Transform`: near = ridden, or within `range` of any `Rider`'s `Transform`. A near one without a collider gets a new entity with `Transform`, `MountCollider{mount}`, `Ungrabbable` and a kinematic box `RigidBody` (half extents x the animal's scale, friction 0.4); a far one's collider entity is destroyed.
3. Collider transforms are set to the animal's trunk centre and rotation (the kinematic body follows its Transform).

An `on_destroy<Mountable>` listener destroys the collider entity.

## Lifecycle

### `preinit`

Creates the storages it uses; connects on_destroy<Mountable>.

### `tick`

Adds Mountables, makes / drops / moves collider entities.

### `finish`

Disconnects on_destroy<Mountable>.

## Expected behaviour

- Every Animal of a listed species (not an AnimalSkin) and every matching AnimalBotProxy gets a Mountable on the first frame its shape can be measured.
- A Mountable has a collider entity iff it is ridden or a Rider is within range.
- Collider entities carry MountCollider, Ungrabbable and a kinematic RigidBody and are destroyed with their Mountable.
- Species whose geometry cannot be loaded are never retried (wanted = 0).

## Ordering

After `AnimalAnimation` and `AnimalGait` (pose of the frame) and the spawners / `AnimalBotSteer` (Animal / proxy entities), before `RigidBody` (bodies of new colliders) and `Physics`. Used by `player_horse`, `player_deer`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Animal`](../components/Animal.md) | **R** (read) | view | species |
| [`AnimalBotProxy`](../components/AnimalBotProxy.md) | **R** (read) | view | species, walk_speed, top_speed |
| [`AnimalSkin`](../components/AnimalSkin.md) | **R** (read) | view | exclude filter: a ragdoll's drawn skin is not mountable |
| [`AnimalPose`](../components/AnimalPose.md) | **R** (read) | all_of | whether a proxy has a skeleton |
| [`Mountable`](../components/Mountable.md) | **RW** (readwrite) | view, emplace, get, on_destroy | emplaced; rider read; collider written |
| [`Rider`](../components/Rider.md) | **R** (read) | view | positions of the riders |
| [`Transform`](../components/Transform.md) | **RW** (readwrite) | view, get, create_entity, emplace, destroy_entity | animal and rider transforms read; collider transforms emplaced and written every frame; collider entities destroyed when no rider is near |
| [`MountCollider`](../components/MountCollider.md) | **W** (write) | create_entity, emplace, destroy_entity | collider entities |
| [`Ungrabbable`](../components/Ungrabbable.md) | **W** (write) | emplace, destroy_entity | on collider entities |
| [`RigidBody`](../components/RigidBody.md) | **W** (write) | emplace, destroy_entity | kinematic box of the collider |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`AnimalLibrary`](../components/AnimalLibrary.md) | **RW** (readwrite) | find, emplace | `animalLibrary(reg)` (src/logic/animals/animal.cpp:154): emplaced and loaded from disk if missing; entries, `species()` (loaded on first use), directory |

## Side effects

- Reads the skinned geometry of each listed species from resources/animals (once)
- Creates and destroys collider entities
- Logs a line per measured species, warnings on load failure

## Scenes

| Scene | Lane |
|---|---|
| `player_deer` | host.pre |
| `player_horse` | host.pre |

## Tests

- MOUNT.* tests/unit/mount.cpp (uses a Mountable without the library)
- HERD.2 tests/unit/animals.cpp

## See also

- [docs/players.md](../../players.md)
- [docs/animals.md](../../animals.md)

