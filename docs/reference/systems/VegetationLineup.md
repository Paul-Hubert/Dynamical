---
title: "VegetationLineup"
kind: system
generated: tools/gen_reference.py
class: "VegetationLineupSys"
scope: "Host"
---
# VegetationLineup
Places one plant of each selected species in a row on the terrain at init, to compare species (and their levels of detail) side by side.
| | |
|---|---|
| Kind | system |
| Class | `VegetationLineupSys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/logic/vegetation/vegetation_scatter.h:56`](../../../src/logic/vegetation/vegetation_scatter.h#L56), [`src/logic/vegetation/vegetation_scatter.cpp:226`](../../../src/logic/vegetation/vegetation_scatter.cpp#L226), [`src/logic/vegetation/vegetation_scatter.cpp:235`](../../../src/logic/vegetation/vegetation_scatter.cpp#L235), [`src/logic/vegetation/vegetation_scatter.cpp:42`](../../../src/logic/vegetation/vegetation_scatter.cpp#L42) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `categories` | [string] | ["tree"] | as VegetationScatter |
| `species` | [string] | [] | as VegetationScatter |
| `max_species` | int | 0 | as VegetationScatter (same params pick the same species) |
| `seed` | uint | 1 | picks the species with `max_species` |
| `origin` | [float, float] | [0, -40] | x, z of the middle of the row |
| `spacing` | float | 4 | metres between two crowns |
| `lods` | bool | false | behind each plant, one copy held at each of its levels of detail, then one drawn from the baked volume |

## Functionality

Only **init** acts (tick is empty). It loads the `VegetationLibrary`, selects species exactly like `VegetationScatter` and needs the `std::shared_ptr<TerrainGenerator>` (does nothing without it). The row is centred on `origin.x`: each species takes `2 * radius + spacing` along +X. For each species it creates the plant at `(x, ground, origin.z)` and, with `lods`, `lods + 1` copies behind it along -Z, each `2 * radius + spacing` further. The ground height comes from `groundHeight` (`src/logic/vegetation/vegetation_scatter.cpp:42`): 30 density samples in a 2x2 column around the heightfield guess, sampled straight from the generator (works before any chunk is loaded), else `surfaceHeight`. The first plant has `Plant::lod = -1` (picks its level by distance), copies have `lod = 0, 1, ...`, and the last copy has `Plant::volume` (-2: drawn from the baked volume of the species). Every position is logged (`VegetationLineup : <id> [level n|volume] at x y z (height m)`). The plants are never destroyed by this system.

## Lifecycle

### `init`

Creates the row of plant entities (Transform + Plant) and logs their positions.

## Expected behaviour

- One plant per selected species at the spawn, on the terrain, plus `lods + 1` copies each when `lods` is set.
- The same selection params as `VegetationScatter` select the same species.
- Without a terrain generator or species nothing is created.

## Ordering

Host; its init needs `ChunkGenerator`'s preinit (the generator). Scene: `vegetation_test` (`lods` from the scene variable, default true).

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Transform`](../components/Transform.md) | **W** (write) | create_entity, emplace | position on the ground (no rotation, scale 1) |
| [`Plant`](../components/Plant.md) | **W** (write) | emplace | species, and forced level of detail or volume for the copies |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`VegetationLibrary`](../components/VegetationLibrary.md) | **RW** (readwrite) | find, emplace | loaded on first use; radius, lods, height, id of the species |
| [`TerrainGenerator`](../components/TerrainGenerator.md) | **R** (read) | find | `std::shared_ptr<TerrainGenerator>`: ground heights |

## Side effects

- Creates plant entities at init
- Logs every plant position
- Reads the vegetation library index on first use

## Scenes

| Scene | Lane |
|---|---|
| `vegetation_test` | host.pre |

## Tests

- tests/unit/vegetation.cpp

## See also

- [docs/vegetation.md](../../../docs/vegetation.md)

