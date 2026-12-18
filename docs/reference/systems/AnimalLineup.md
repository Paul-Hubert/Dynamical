---
title: "AnimalLineup"
kind: system
generated: tools/gen_reference.py
class: "AnimalLineupSys"
scope: "Host"
---
# AnimalLineup

Lays the animals of the library out in rows on the ground, smallest in front, each cycling through its clips (scene `animals_test`).

| | |
|---|---|
| Kind | system |
| Class | `AnimalLineupSys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/logic/animals/animal_lineup.h:40`](../../../src/logic/animals/animal_lineup.h#L40), [`src/logic/animals/animal_lineup.cpp:19`](../../../src/logic/animals/animal_lineup.cpp#L19), [`src/logic/animals/animal_lineup.cpp:67`](../../../src/logic/animals/animal_lineup.cpp#L67), [`src/logic/animals/animal_lineup.cpp:164`](../../../src/logic/animals/animal_lineup.cpp#L164), [`src/logic/animals/animal_lineup.cpp:189`](../../../src/logic/animals/animal_lineup.cpp#L189) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `species` | string[] | all the library | library ids to show |
| `origin` | [x, z] | most level ground within 400 m, + 7 m in z | middle of the first row |
| `camera` | bool | true | puts the desktop camera 8 m in front of the first row, 3 m up |
| `per_row` | int | 10 | animals per row (at least 1) |
| `gap` | float | 1 | metres between two animals and between rows |
| `clips` | string | all | `all` (each clip in turn), a kind (`walk`, `idle`, `run`, `eat`, `rest`, `trot`, `other`), a clip name, or `none` (bind pose: no clip matches) |
| `seconds` | float | 4 | how long a looping clip is held (rounded to whole cycles) |
| `yaw` | float | 180 | degrees about +Y; 180 faces +Z, toward the camera |

## Functionality

A viewer for the animal library.

**init** (src/logic/animals/animal_lineup.cpp:67). The species are the `species` ids (unknown ones warned and skipped) or every entry of the library. The ground is the context's `GroundField`, else a `TerrainField` over the `TerrainGenerator`; without an `origin` the origin is `levelGround(generator, (12, 14)) + (0, 7)` and is logged. With `camera` the `Camera` is put at the origin + 8 m in z, 3 m over the ground, yaw 0, pitch -0.25. Species are sorted by `max(length, height)` (small first) and laid out in rows of `per_row` going toward -Z; each animal takes `max(width, 0.3 length) + gap` of the row, a row is as deep as its longest animal. Each animal's species is loaded; its position is put on the ground (`ground->top`, else the generator's surface height) and lifted by `-min.y` when its feet are near y = 0. One entity per animal: `Transform` (yaw `yaw`), `Animal` (species) and `AnimalShow` with the clip list: every clip that matches `clips` (all, the kind, or the name), with the species' plain role clip of that kind moved first. Each animal is logged with its position, height and clip count.

**tick** (src/logic/animals/animal_lineup.cpp:164). For each `Animal` + `AnimalShow` with clips: `left -= dt`; when it runs out (or no clip has started), the next clip of the list is played (`Animal::play(clip, 0.25)`, `rate = 1`) and held for a whole number of cycles closest to `seconds` when it loops, or its duration + 0.5 s when it does not.

## Lifecycle

### `preinit`

Creates the `Animal`, `AnimalPose`, `AnimalShow`, `Transform` storages (src/logic/animals/animal_lineup.cpp:60).

### `init`

Chooses species and origin, moves the camera, creates one entity per animal in rows (src/logic/animals/animal_lineup.cpp:67).

### `tick`

Advances each animal's show to its next clip when the current one has been held long enough (src/logic/animals/animal_lineup.cpp:164).

## Expected behaviour

- One entity per selected species whose files load, on the ground, smallest animals in the first row (nearest the camera).
- Each animal cycles through its matching clips forever; with `clips=none` (or no match) it stays in the bind pose.
- Positions are deterministic for a library and a terrain seed (the origin search is deterministic).

## Ordering

Before `AnimalAnimation` (it calls `Animal::play`). After `PlayerControl` so the camera move at init is not overwritten. Scene: `animals_test`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Transform`](../components/Transform.md) | **W** (write) | create_entity, emplace | position on the ground and yaw at init |
| [`Animal`](../components/Animal.md) | **RW** (readwrite) | emplace, view | emplaced with `species`; each tick reads `clip`, `species` and calls `play()`, sets `rate` |
| [`AnimalShow`](../components/AnimalShow.md) | **RW** (readwrite) | emplace, view | clip list, index and time left |
| [`AnimalPose`](../components/AnimalPose.md) | **R** (read) |  | storage created in preinit only |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`AnimalLibrary`](../components/AnimalLibrary.md) | **RW** (readwrite) | find, emplace | Through `animalLibrary(reg)` (src/logic/animals/animal.cpp:154): emplaced and loaded from `animalsDirectory()` on first use; `species(index)` loads a species' files lazily and caches it (or marks it failed), so even a lookup mutates the cache |
| [`Camera`](../components/Camera.md) | **W** (write) | find | position, yaw and pitch set at init when `camera` |
| [`GroundField`](../components/GroundField.md) | **R** (read) | find | `std::shared_ptr<GroundField>`: heights of the animals |
| [`TerrainGenerator`](../components/TerrainGenerator.md) | **R** (read) | find | `std::shared_ptr<TerrainGenerator>`: `levelGround`, fallback heights and `TerrainField` |

## Side effects

- Creates one entity per animal at init (never destroyed)
- Loads every selected species' files at init
- Logs the origin and each animal's position; warns about unknown ids
- Moves the desktop camera

## Scenes

| Scene | Lane |
|---|---|
| `animals_test` | host.pre |

## See also

- [docs/animals.md#engine](../../animals.md#engine)

