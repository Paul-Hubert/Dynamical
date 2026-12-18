---
title: "Herds"
kind: system
generated: tools/gen_reference.py
class: "HerdSys"
scope: "Host"
---
# Herds

World-anchored herds of library animals that spawn around the viewer, graze, travel to new places within range of their home, keep apart and round tree trunks, stand on the ground and lean with it.

| | |
|---|---|
| Kind | system |
| Class | `HerdSys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/logic/animals/herd.h:97`](../../../src/logic/animals/herd.h#L97), [`src/logic/animals/herd.cpp:71`](../../../src/logic/animals/herd.cpp#L71), [`src/logic/animals/herd.cpp:138`](../../../src/logic/animals/herd.cpp#L138), [`src/logic/animals/herd.cpp:226`](../../../src/logic/animals/herd.cpp#L226), [`src/logic/animals/herd.cpp:412`](../../../src/logic/animals/herd.cpp#L412), [`src/logic/animals/herd.cpp:558`](../../../src/logic/animals/herd.cpp#L558), [`src/logic/animals/animal_lineup.cpp:193`](../../../src/logic/animals/animal_lineup.cpp#L193) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `definition` | string \| object | herds/tautavel.herds.json | path under `./resources/`, or the definition object itself (`HerdDefinition::parse` format) |
| `seed` | uint | definition's (1) | overrides `HerdParams::seed`: places and composes the herds |
| `cell` | float | definition's (code 180, tautavel 170) | metres: the world is cut in cells, at most one herd each (>= 10) |
| `density` | float | definition's (code 0.7, tautavel 0.75) | part of the cells with a herd |
| `radius` | float | definition's (420) | metres: herds whose home is this close to the viewer are spawned; despawned beyond radius + 0.4 cell |
| `range` | float | definition's (140) | metres a herd wanders from its home |
| `max_slope` | float | definition's (18) | degrees: land steeper than this is not a home nor a destination |
| `graze` | [min, max] | definition's ([20, 60]) | seconds a herd stays before moving on |
| `centre` | [x, z] | none (the desktop camera) | fixed point herds are kept around |
| `procedural` | bool | true | members get an `AnimalGait` (needs `AnimalGait` in the scene) |
| `style` | object (GaitStyle) | GaitStyle defaults | the style of that procedural walk |

## Functionality

**Definition** (`HerdDefinition::parse`, src/logic/animals/herd.cpp:71). `HerdParams` (seed, cell, density, radius, range, max_slope, graze) and a list of `HerdKind`s (name, weight, count range, spacing, scale range, `where` against the forest cover, members with weights and per-member scales). Scene params override the file's values. Members missing from the library or without a walk clip are dropped with a warning; kinds with no member are dropped. A malformed file logs an error and leaves the system inert.

**Deterministic cells** (`describe`, src/logic/animals/herd.cpp:226). A cell's RNG (PCG) is seeded by hashing the seed and the cell coordinates; every draw is made in the same order whatever is kept, so a cell always has the same herd: a roll against `density`, a kind by weight, a home tried 10 times inside the middle 70 % of the cell until it `suits` the kind (heightfield slope over 6 m <= `max_slope`; with a `ForestField`, cover < 0.25 for `open`, 0.1..0.8 for `edge`, > 0.6 for `forest`), the count, extent `0.55 spacing sqrt(count)`, and per member its species, scale, a slot in the disc kept 0.7 spacing apart, a yaw and an initial clip time. The herd's travel speed is 0.85 x its slowest member's walk speed (walk clip speed x scale, or 0.6 lengths/s).

**Streaming** (`tick`, src/logic/animals/herd.cpp:558). The viewer is `centre` or the `Camera` position. Herds whose centre is farther than `radius + 0.4 cell` are despawned (entities destroyed; a member with `AnimalSteer` or `SteeredWalk` loses its `HerdAnimal` and is left to whoever steers it). Every 0.5 s the cells within `radius` are scanned and each new herd whose home is within `radius` is spawned: per member an entity with `Transform` (scale), `Animal` (species, idle or walk clip, time), `HerdAnimal` and, with `procedural`, `AnimalGait` with the `style`. Trunk positions (`Plant` entities taller than 2.5 m per `VegetationLibrary`, radius `0.15 + 0.015 h` up to 0.6 m) are re-bucketed in 8 m cells when the plant count changed, at most twice a second.

**Herd behaviour** (`updateHerd`, src/logic/animals/herd.cpp:360). Grazing, a timer runs out, then a destination within `range` of home, at least 3 extents + 10 m away, that suits the kind and whose way crosses no slope over `max_slope + 6` is drawn (12 tries); travelling, the centre moves toward it at the herd speed, at a quarter of it when the members lag on average more than 1.5 extents + 3 m; on arrival a new graze time is drawn.

**Member behaviour** (`updateMember`, src/logic/animals/herd.cpp:412). A member that someone steers (`AnimalSteer` or `SteeredWalk`) is let go: its herd state follows its `Transform` and `HerdAnimal` reports it standing. Otherwise, standing, when its timer runs out it may pick a new spot near its slot (30 % if not travelling) and plays an in-place idle or eat clip (eat twice as likely, not while travelling) for 5 to 14 s (loops) or the clip's duration. It starts moving when its target (herd centre + spot) is farther than 1 (or 1.5 travelling) reach (0.4 length + 0.3 m), stops within 0.3 reach. Steering is toward the target plus repulsion from other members (within 0.45 x summed lengths) and from trunks (round them, never inside); when standing and pushed hard it steps its spot aside. Yaw turns at a limited rate (`2.2/length` rad/s clamped 0.9..4), speed eases toward walk speed x alignment x arrival x 1.3 catch-up. Height is the mean of the ground under it and 0.3 lengths ahead and behind (`GroundField`), pitch follows the slope. A moving member plays its walk clip; without `AnimalGait` its rate matches the speed (0.5..1.8). The `Transform` is written (feet lifted to the ground) and `HerdAnimal::moving` / `speed`.

**Stats.** Each tick `HerdStats` is rebuilt: counts and per herd a `HerdInfo` (cell, kind name, centre of its animals on the ground, extent, animal count, travelling). The system also publishes itself as the `HerdSys*` context variable, used by `HerdWatch` and `CameraWalk` for `describe`/`nearest`/`def`.

## Lifecycle

### `preinit`

Creates the `Animal`, `AnimalPose`, `HerdAnimal`, `AnimalSteer`, `SteeredWalk`, `AnimalGait`, `Transform`, `Plant` storages; emplaces `HerdStats` and `insert_or_assign`s `HerdSys*` = this (src/logic/animals/herd.cpp:149).

### `init`

Loads and parses the definition with the scene overrides; picks the generator, the ground field (context `GroundField`, else `TerrainField`, else `PlaneField`) and the `ForestField`; logs a summary (src/logic/animals/herd.cpp:162).

### `tick`

Despawns far herds, spawns new ones every 0.5 s, rebuilds trunks when plants changed, updates herds and members, rebuilds `HerdStats` (src/logic/animals/herd.cpp:558).

### `finish`

Despawns every herd (destroys member entities that are not steered) (src/logic/animals/herd.cpp:627).

## Expected behaviour

- The same seed and definition give the same herds in the same cells, regardless of the order the viewer visits them (HERD.1).
- Members stand on the ground, never walk faster than 1.3 x their scaled walk speed, and travelling herds move them more than 3 m (HERD.1); a different seed gives different herds; after `finish` no `HerdAnimal` is left (HERD.1).
- A member given an `AnimalSteer` is let go and keeps existing when its herd despawns (its `HerdAnimal` is removed); when the steering is gone it rejoins its herd (HERD.2).
- Herds exist only within `radius` of the viewer (hysteresis of 0.4 cell for despawning).
- No herd home is on land steeper than `max_slope`.

## Ordering

Before `AnimalAnimation` and `AnimalGait` (it picks clips and moves Transforms). After `Forest` (plants used as trunks, `ForestField`) and after `SteeredWalk`'s users set `AnimalSteer`. Before `HerdWatch` and `CameraWalk`, which read `HerdStats`. Scenes: `forest_herds`, `forest_herds_watch`, `player_horse`, `tautavel_walk`, `tautavel_walk_torch`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Transform`](../components/Transform.md) | **RW** (readwrite) | create_entity, emplace, get, view, destroy_entity | emplaced at spawn; written each tick for free members, read for steered ones; read with `Plant` for trunks |
| [`Animal`](../components/Animal.md) | **RW** (readwrite) | emplace, get, destroy_entity | emplaced at spawn (species, idle/walk clip, time); `play()` and `rate` while grazing and walking; `clip` read |
| [`HerdAnimal`](../components/HerdAnimal.md) | **RW** (readwrite) | emplace, get, remove, destroy_entity | emplaced at spawn (herd kind, cell); `moving`, `speed` written each tick; removed from a steered member when its herd despawns |
| [`AnimalGait`](../components/AnimalGait.md) | **RW** (readwrite) | emplace, all_of, destroy_entity | emplaced with the style when `procedural`; its presence means the rate is left to AnimalGait |
| [`AnimalSteer`](../components/AnimalSteer.md) | **R** (read) | all_of | `any_of<AnimalSteer, SteeredWalk>`: the member is steered by someone else (a rider) |
| [`SteeredWalk`](../components/SteeredWalk.md) | **R** (read) | all_of | same test as AnimalSteer |
| [`Plant`](../components/Plant.md) | **R** (read) | view | trees as trunks to walk round; storage size watched for changes |
| [`AnimalPose`](../components/AnimalPose.md) | **R** (read) |  | storage created in preinit only |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`HerdStats`](../components/HerdStats.md) | **W** (write) | emplace, get | rebuilt every tick |
| [`HerdSys`](../components/HerdSys.md) | **W** (write) | emplace_or_replace | `HerdSys*` = this, `insert_or_assign` in preinit |
| [`AnimalLibrary`](../components/AnimalLibrary.md) | **RW** (readwrite) | find, emplace | Through `animalLibrary(reg)` (src/logic/animals/animal.cpp:154): emplaced and loaded from `animalsDirectory()` on first use; `species(index)` loads a species' files lazily and caches it (or marks it failed), so even a lookup mutates the cache |
| [`Camera`](../components/Camera.md) | **R** (read) | find | the viewer position when no `centre` param |
| [`GroundField`](../components/GroundField.md) | **R** (read) | find | `std::shared_ptr<GroundField>`: ground heights |
| [`TerrainGenerator`](../components/TerrainGenerator.md) | **R** (read) | find | `std::shared_ptr<TerrainGenerator>`: land slope (heightfield) and fallback ground |
| [`ForestField`](../components/ForestField.md) | **R** (read) | find | `std::shared_ptr<ForestField>`: forest cover for `where` |
| [`VegetationLibrary`](../components/VegetationLibrary.md) | **R** (read) | find | species heights of the plants for the trunk list |

## Side effects

- Creates and destroys animal entities as herds stream in and out around the viewer; destroys them all in finish
- Reads `resources/<definition>` (JSON) at init
- Deterministic per-cell PCG random draws seeded by `seed` and the cell
- Logs the definition summary (info), each spawned herd (debug), warnings for unusable members, errors for a bad definition

## Scenes

| Scene | Lane |
|---|---|
| `forest_herds` | host.pre |
| `forest_herds_watch` | host.pre |
| `player_horse` | host.pre |
| `tautavel_walk` | host.pre |
| `tautavel_walk_torch` | host.pre |

## Tests

- HERD.1, HERD.2 in tests/unit/animals.cpp

## See also

- [docs/animals.md#herds](../../animals.md#herds)

