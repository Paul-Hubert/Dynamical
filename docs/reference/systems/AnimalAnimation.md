---
title: "AnimalAnimation"
kind: system
generated: tools/gen_reference.py
class: "AnimalAnimationSys"
scope: "Host"
---
# AnimalAnimation
Advances the clip of every `Animal` by the frame time and writes its `AnimalPose` (local joints, model-space joint matrices, skinning matrices), in parallel on the taskflow executor.
| | |
|---|---|
| Kind | system |
| Class | `AnimalAnimationSys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/logic/animals/animal.h:199`](../../../src/logic/animals/animal.h#L199), [`src/logic/animals/animal.cpp:401`](../../../src/logic/animals/animal.cpp#L401), [`src/logic/animals/animal.cpp:419`](../../../src/logic/animals/animal.cpp#L419), [`src/logic/animals/animal.cpp:425`](../../../src/logic/animals/animal.cpp#L425), [`src/logic/animals/animal_lineup.cpp:185`](../../../src/logic/animals/animal_lineup.cpp#L185) |

## Functionality

The kinematic animation player of the animal library. Every entity with an `Animal` component (species index, clip, time, rate, the previous clip and its fade) gets, each tick, its pose evaluated from the species' baked clips.

**Advance (main thread, src/logic/animals/animal.cpp:436).** For each `Animal` the species is fetched from the `AnimalLibrary` context variable (`library.species(animal.species)`, loaded from disk on first use; entities whose species is missing or failed are skipped and keep whatever pose they had). A clip index past the species' clip count is reset to -1 (the bind pose). `time += dt * rate`; while a cross fade is running (`fade < fade_duration`) `fade += dt` and `previous_time += dt * previous_rate`. An `AnimalPose` is emplaced on the entity when it has none. Pointers to the animal, its pose and its species are collected in a list.

**Evaluate (src/logic/animals/animal.cpp:401, `evaluate`).** `AnimalSpecies::sample` reads the clip at `time` (wrapped when the clip loops, clamped at its ends otherwise; linear keys for translation and scale, normalised lerp of int16 quaternions for rotation). With `in_place` (the default) the travel of the clip's motion joint (`root_motion * time / duration`) is removed so that whoever moves the `Transform` moves the animal. During a fade the previous clip is sampled into a scratch pose and blended into the new one with a smoothstep weight (`blend`: lerp of translation and scale, shortest-way nlerp of rotation). Then `worldMatrices` composes the joints down the parent hierarchy (model space, parents first) and `skinMatrices` multiplies by the inverse bind matrices. Results go to `AnimalPose::local`, `world` and `skin`.

**Parallelism.** When a `tf::Executor` is in the context and there are more than 32 animals, the list is cut into batches of 16 and evaluated as a taskflow, waited for before `tick` returns (zone `Evaluate animal poses`); otherwise it runs on the calling thread. Each batch only writes the poses of its own entities.

The system knows nothing of where the animal goes: `Herds`, `AnimalWalkers`, `AnimalLineup`, `SteeredWalk` and `Mounting`/`MountSpawn` choose clips (`Animal::play`) and rates before it; `AnimalGait` after it overwrites `world`/`skin` of walking animals with the procedural walk; `AnimalPass` draws `Transform` + `Animal` + `AnimalPose`.

## Lifecycle

### `preinit`

Creates the `Animal` and `AnimalPose` storages and calls `animalLibrary(reg)`, which loads `resources/animals/library.json` into the `AnimalLibrary` context variable (src/logic/animals/animal.cpp:419).

### `tick`

Advances times and fades, emplaces missing `AnimalPose`s, evaluates every pose (taskflow when > 32 animals) (src/logic/animals/animal.cpp:425).

## Expected behaviour

- After a tick every `Animal` whose species loads has an `AnimalPose` with `local`, `world` and `skin` sized to the species' joint count.
- The bind pose (`clip == -1`) skins to the identity (ANIMAL.2).
- `time` grows by `dt * rate`; `Animal::play(next, s)` blends from the old clip over `s` seconds with a smoothstep weight, the old clip still advancing at its own rate (ANIMAL.3).
- A clip index out of range is reset to -1 rather than read out of bounds.
- Poses are complete when `tick` returns (the taskflow is waited for).

## Ordering

In the host `pre` list after every system that picks clips or rates (`AnimalLineup`, `AnimalWalkers`, `Herds`, `SteeredWalk`, `MountSpawn`/`Mounting`) and before `AnimalGait`, which replaces the world/skin matrices of walking animals, and before the renderer's `AnimalPass`. Scenes: `animals_test`, `animals_gait`, `forest_herds`, `forest_herds_watch`, `player_horse`, `tautavel_walk`, `tautavel_walk_torch`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Animal`](../components/Animal.md) | **RW** (readwrite) | view | reads `species`, `clip`, `rate`, `previous_rate`, `fade_duration`; writes `time`, `fade`, `previous_time`, and `clip = -1` when out of range |
| [`AnimalPose`](../components/AnimalPose.md) | **W** (write) | try_get, emplace | emplaced when missing; `local`, `world` and `skin` fully rewritten by `evaluate` |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`AnimalLibrary`](../components/AnimalLibrary.md) | **RW** (readwrite) | find, emplace | Through `animalLibrary(reg)` (src/logic/animals/animal.cpp:154): emplaced and loaded from `animalsDirectory()` on first use; `species(index)` loads a species' files lazily and caches it (or marks it failed), so even a lookup mutates the cache |
| [`Executor`](../components/Executor.md) | **R** (read) | find | when present and more than 32 animals, poses are evaluated as a taskflow in batches of 16 |

## Side effects

- Reads `resources/animals/library.json` (preinit) and each species' `species/<id>.json`, `.bin` (skeleton part) and `.anim` on first use, on the main thread
- Logs the library size, or a warning when there is no library; logs an error once per species that fails to load
- Runs a taskflow on the shared executor (waited for)

## Scenes

| Scene | Lane |
|---|---|
| `animals_gait` | host.pre |
| `animals_test` | host.pre |
| `forest_herds` | host.pre |
| `forest_herds_watch` | host.pre |
| `player_horse` | host.pre |
| `tautavel_walk` | host.pre |
| `tautavel_walk_torch` | host.pre |

## Tests

- ANIMAL.1, ANIMAL.2, ANIMAL.3, ANIMAL.library in tests/unit/animals.cpp

## See also

- [docs/animals.md](../../../docs/animals.md)

