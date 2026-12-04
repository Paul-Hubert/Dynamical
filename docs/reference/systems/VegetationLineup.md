# VegetationLineup

`VegetationLineupSys` · [`src/logic/vegetation/vegetation_scatter.cpp`](../../../src/logic/vegetation/vegetation_scatter.cpp) · scope Host · renderer no · folder [src/logic/vegetation](../folders/src/logic/vegetation/README.md)

One plant of each selected species in a row on the terrain, to compare them side by side. With `lods`, each plant gets a column behind it: one copy held at each level of detail, and a last one drawn from the species' baked volume.

## Behaviour

**Constructor**: reads `spacing`, `lods`, `origin` (two-element array: x and z), and keeps `species`, `categories`, `max_species`, `seed` as the selection.

**init**

1. Loads the [VegetationLibrary](../components/VegetationLibrary.md) and selects the species exactly as [VegetationScatter](VegetationScatter.md) does (same params, same species).
2. Needs the context's `std::shared_ptr<TerrainGenerator>` ([ChunkGenerator](ChunkGenerator.md)); does nothing without it or without species.
3. The row is centred on `origin.x`, along +X: each species takes its crown diameter (`2 x radius`) plus `spacing`.
4. For each species, `rows = lods ? species lods + 1 : 0`; row 0 is at `z = origin.y`, row r at `origin.y - r x (2 radius + spacing)`. The ground height comes from the density function (two columns of samples around the heightfield guess, 30 samples deep), or the heightfield height when no surface is found there. Chunks need not be loaded.
5. Each plant is an entity with a [Transform](../components/Transform.md) (position only) and a [Plant](../components/Plant.md): `lod` -1 for row 0 (level by distance), `row - 1` for the copies, and `Plant::volume` for the last row when `lods` is on. One log line per plant with its position (and the species height for row 0).

**tick** does nothing. The plants are never destroyed by the system.

## Parameters

| Param | Default | Meaning |
|---|---|---|
| `categories` | ["tree"] | library categories |
| `species` | none | exact list of ids, overrides `categories` |
| `max_species` | 0 | keep this many, picked with `seed`; 0 all |
| `seed` | 1 | picks the species with `max_species` |
| `origin` | [0, -40] | x and z of the middle of the row |
| `spacing` | 4 | metres between two crowns |
| `lods` | false | a copy per level of detail behind each plant, and one from the baked volume |

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [Transform](../components/Transform.md) | create | init | plant position on the ground |
| [Plant](../components/Plant.md) | create | init | species and forced level |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [VegetationLibrary](../components/VegetationLibrary.md) | create, read | init | selection, radius, lods, height |
| [TerrainGenerator](../components/TerrainGenerator.md) | read | init | ground height (required, else nothing is placed) |

## Side effects

- Creates the plant entities in init, logs their positions.

## Order and dependencies

- After [ChunkGenerator](ChunkGenerator.md) (its generator is made in preinit).
- Scene: `vegetation_test` (`lods: ${lods}` true, `max_species: ${max_species}` 6, `seed: ${veg_seed}`, trees).

## Tests

- No unit test. Capture `lighting_volumes` (scene `vegetation_test`) shows the row and its volume copies.
