---
title: "VegetationScatter"
kind: system
generated: tools/gen_reference.py
class: "VegetationScatterSys"
scope: "Host"
---
# VegetationScatter
Test scattering: a few random plants of selected vegetation-library species on every chunk crossing the surface, deterministic per seed and chunk.
| | |
|---|---|
| Kind | system |
| Class | `VegetationScatterSys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/logic/vegetation/vegetation_scatter.h:27`](../../../src/logic/vegetation/vegetation_scatter.h#L27), [`src/logic/vegetation/vegetation_scatter.cpp:125`](../../../src/logic/vegetation/vegetation_scatter.cpp#L125), [`src/logic/vegetation/vegetation_scatter.cpp:136`](../../../src/logic/vegetation/vegetation_scatter.cpp#L136), [`src/logic/vegetation/vegetation_scatter.cpp:142`](../../../src/logic/vegetation/vegetation_scatter.cpp#L142), [`src/logic/vegetation/vegetation_scatter.cpp:155`](../../../src/logic/vegetation/vegetation_scatter.cpp#L155), [`src/logic/vegetation/vegetation_scatter.cpp:200`](../../../src/logic/vegetation/vegetation_scatter.cpp#L200), [`src/logic/vegetation/vegetation_scatter.cpp:80`](../../../src/logic/vegetation/vegetation_scatter.cpp#L80) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `per_chunk` | int | 6 | candidate plants per chunk (some are dropped: no surface, too steep) |
| `seed` | uint | 1 | places the plants; also picks the species with `max_species` |
| `scale` | [float, float] | [0.8, 1.2] | uniform scale range |
| `max_slope` | float | 35 | degrees: steeper ground gets no plant |
| `categories` | [string] | ["tree"] | every species of these library categories (ground, shrub, tree) |
| `species` | [string] | [] | exactly these species ids (overrides categories) |
| `max_species` | int | 0 | keep this many of the selected species, picked with `seed` (0: all) |

## Functionality

**preinit**: `Plant` and `ChunkPlants` storages, `on_destroy<ChunkPlants>` hook. **init**: loads the `VegetationLibrary` and resolves the selection (`selectSpecies`, `src/logic/vegetation/vegetation_scatter.cpp:80`): the listed `species` ids (unknown ones warned), else every species whose category is in `categories`; with `max_species` > 0 a partial Fisher-Yates with `std::mt19937(seed)` keeps that many (sorted) — the same params pick the same species in `VegetationLineup`. Logs the selection.

**tick**: when species are selected and `per_chunk > 0`, every chunk with `ChunkC` + `ChunkVolume`, without `ChunkPlants` and not `ChunkDestroying` is scattered (all of them the same frame). `scatter` emplaces `ChunkPlants`, seeds an `mt19937` with a hash of the chunk position and `seed`, and for each of `per_chunk` candidates draws x, z (in the chunk's own cubes), species, yaw and scale *before* testing anything (so a plant does not depend on the ones before it). It keeps the candidate when the column has a surface inside the chunk's own cubes (densities interpolated in x/z, crossing found between samples in y), the four neighbouring columns one sample away have one too, and the normal from those heights has `y >= cos(max_slope)`. The plant (`Transform` sunk like the forest's, yaw, scale; `Plant{species}`) is listed in `ChunkPlants`. Destroying the chunk destroys its plants. **finish** disconnects the hook.

## Lifecycle

### `preinit`

Creates `Plant` and `ChunkPlants` storages, connects `on_destroy<ChunkPlants>`.

### `init`

Loads the vegetation library and selects the species.

### `tick`

Scatters plants on every new chunk with a volume.

### `finish`

Disconnects the destroy hook.

## Expected behaviour

- The same seed gives the same plants on a chunk whatever the load order (VEG.2).
- Plants stand on the surface of their chunk and go away with it (VEG.2).
- No plant on ground steeper than `max_slope`; at most `per_chunk` plants a chunk.
- With no species selected (empty library) nothing happens.

## Ordering

Host pre tick after `ChunkGenerator` (consumes `ChunkVolume`). Scene: `vegetation_test` (with `per_chunk` 40, `max_species` 6, `categories` [tree]).

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`ChunkC`](../components/ChunkC.md) | **R** (read) | view, get | chunk position: seed and world position |
| [`ChunkVolume`](../components/ChunkVolume.md) | **R** (read) | view, get | densities: surface and slope |
| [`ChunkDestroying`](../components/ChunkDestroying.md) | **R** (read) | view | excluded |
| [`ChunkPlants`](../components/ChunkPlants.md) | **RW** (readwrite) | view, emplace, get, on_destroy | marks a scattered chunk and lists its plants; on_destroy destroys them |
| [`Transform`](../components/Transform.md) | **W** (write) | create_entity, emplace, destroy_entity | plant position, yaw, scale; plants of a destroyed chunk are destroyed |
| [`Plant`](../components/Plant.md) | **W** (write) | emplace, destroy_entity | species index |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`VegetationLibrary`](../components/VegetationLibrary.md) | **RW** (readwrite) | find, emplace, get | loaded on first use; categories, ids and heights of the species |

## Side effects

- Creates and destroys plant entities
- Reads `resources/vegetation/library.json` on first use
- Logs the selected species, warnings for unknown ids

## Scenes

| Scene | Lane |
|---|---|
| `vegetation_test` | host.pre |

## Tests

- VEG.2 tests/unit/vegetation.cpp

## See also

- [docs/vegetation.md](../../../docs/vegetation.md)

