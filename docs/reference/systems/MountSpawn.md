---
title: "MountSpawn"
kind: system
generated: tools/gen_reference.py
class: "MountSpawnSys"
scope: "Host"
---
# MountSpawn

Places a row of kinematic animals of one species on the ground at the start, to be ridden.

| | |
|---|---|
| Kind | system |
| Class | `MountSpawnSys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/logic/player/mount.h:152`](../../../src/logic/player/mount.h#L152), [`src/logic/player/mount.cpp:482`](../../../src/logic/player/mount.cpp#L482), [`src/logic/player/mount.cpp:492`](../../../src/logic/player/mount.cpp#L492), [`src/logic/player/mount.cpp:499`](../../../src/logic/player/mount.cpp#L499) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `species` | string | "horse" | id of the library's species |
| `count` | int | 3 | animals in the row |
| `position` | [float, float] | [4, -6] | x, z of the first one, metres |
| `spacing` | float | 3 | metres along +x between them |
| `yaw` | float | 90 | degrees; each animal is turned by -25, 0 or +25 degrees more (i % 3 - 1) |

## Functionality

`init` (src/logic/player/mount.cpp:499) finds the species in the animal library (a warning and nothing when missing). The ground is the `std::shared_ptr<GroundField>` context variable, else a `TerrainField` built from the `std::shared_ptr<TerrainGenerator>` context variable with a new `MarchingCubes`, else none (y = 0). For each of `count` animals at `position + i x spacing` along x it takes the ground's `top(x, z)` height, lifts it by -min.y when the species' model is grounded (its min.y within 20 % of its height of 0), and creates an entity with a `Transform` (yaw + 25 x (i % 3 - 1) degrees), an `Animal` (species, idle clip or else walk, time 0.7 x i) and an `AnimalGait`. The animals stand until a rider's `AnimalSteer` makes `SteeredWalk` walk them; `Mountables` makes them mountable.

## Lifecycle

### `preinit`

Creates the storages of Animal, AnimalPose, AnimalGait, Transform.

### `init`

Spawns the row of animals.

### `tick`

Nothing.

## Expected behaviour

- Exactly `count` Animal entities are created when the species exists, none otherwise.

## Ordering

Needs `AnimalAnimation` after it (poses) and `AnimalGait` for the procedural walk; before `Mountables`. Used by `player_horse`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Transform`](../components/Transform.md) | **W** (write) | create_entity, emplace | on the ground |
| [`Animal`](../components/Animal.md) | **W** (write) | emplace | species, clip, time |
| [`AnimalGait`](../components/AnimalGait.md) | **W** (write) | emplace | default |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`AnimalLibrary`](../components/AnimalLibrary.md) | **RW** (readwrite) | find, emplace | `animalLibrary(reg)` (loads it from disk if missing): find, species (min, max, idle, walk) |
| [`GroundField`](../components/GroundField.md) | **R** (read) | find | `find<std::shared_ptr<GroundField>>()`: top(x, z) |
| [`TerrainGenerator`](../components/TerrainGenerator.md) | **R** (read) | find | `find<std::shared_ptr<TerrainGenerator>>()`: builds a TerrainField when there is no GroundField |

## Side effects

- Creates `count` animal entities
- May load the animal library from disk
- Logs a warning when the species is missing
- Reads `./resources/mclookup.bin` when it builds a `TerrainField` (new `MarchingCubes`)

## Scenes

| Scene | Lane |
|---|---|
| `player_horse` | host.pre |

## See also

- [docs/players.md](../../players.md)
- [docs/animals.md](../../animals.md)

