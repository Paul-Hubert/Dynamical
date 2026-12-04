# VegetationScatter

`VegetationScatterSys` · [`src/logic/vegetation/vegetation_scatter.cpp`](../../../src/logic/vegetation/vegetation_scatter.cpp) · scope Host · renderer no · folder [src/logic/vegetation](../folders/src/logic/vegetation/README.md)

Test scattering, to look at the library's species in the world: a few random plants of the selected species on every chunk that crosses the surface. The plants of a chunk depend only on the chunk position and the seed, whatever the order chunks load in, and are destroyed with the chunk.

## Behaviour

**Constructor**: reads `per_chunk`, `seed`, `max_slope`, `scale` (two-element array), and keeps `species`, `categories`, `max_species`, `seed` as the selection.

**preinit**: creates the `Plant` and `ChunkPlants` storages and connects to `on_destroy<ChunkPlants>`.

**init**: loads the [VegetationLibrary](../components/VegetationLibrary.md) and selects the species:

- `species` (a non-empty list of ids): exactly these; unknown ids are warned about and left out;
- else every species whose category is in `categories` (default `["tree"]`), cut to `max_species` (when > 0) by a partial Fisher-Yates shuffle with `std::mt19937(seed)` (not `std::shuffle`, whose result depends on the standard library), then sorted. The same params pick the same species in [VegetationLineup](VegetationLineup.md).

Logs `per_chunk` and the selected ids.

**tick**: does nothing when no species was selected or `per_chunk <= 0`. Otherwise scatters on every chunk with a [ChunkC](../components/ChunkC.md) and a [ChunkVolume](../components/ChunkVolume.md) and no [ChunkPlants](../components/ChunkPlants.md) or [ChunkDestroying](../components/ChunkDestroying.md) (no per-tick budget):

1. Emplaces an empty `ChunkPlants`. Returns if the volume is not 67³ samples.
2. An `std::mt19937` seeded by a hash of the chunk position and `seed`. For each of `per_chunk` draws (all five numbers are drawn every time, so a plant does not depend on the ones before it): x and z in the chunk's cubes, a species, a yaw, a scale in `scale`.
3. The highest surface of the column at (x, z) within the chunk's own cubes (density bilinear in x and z); skipped if none. The heights one sample away in x and z give the normal; skipped when `normal.y < cos(max_slope)`.
4. The position is sunk by `min(0.02 x species height, 0.15) x scale x (1 + 4 (1 - normal.y))`. A new entity gets a [Transform](../components/Transform.md) (yaw about Y, uniform scale) and a [Plant](../components/Plant.md); it is listed in `ChunkPlants`.

**on_destroy of ChunkPlants** (signal): destroys every listed plant still valid.

**finish**: disconnects the signal.

## Parameters

| Param | Default | Meaning |
|---|---|---|
| `per_chunk` | 6 | draws per chunk (plants on steep or missing ground are skipped) |
| `seed` | 1 | picks the species (with `max_species`) and places the plants |
| `scale` | [0.8, 1.2] | uniform scale range |
| `max_slope` | 35 | degrees |
| `categories` | ["tree"] | library categories (`ground`, `shrub`, `tree`) |
| `species` | none | exact list of species ids, overrides `categories` |
| `max_species` | 0 | keep this many of the category's species, 0 all |

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [ChunkC](../components/ChunkC.md) | read | tick | chunk position |
| [ChunkVolume](../components/ChunkVolume.md) | read | tick | surface and slope |
| [ChunkDestroying](../components/ChunkDestroying.md) | read | tick | excluded |
| [ChunkPlants](../components/ChunkPlants.md) | create | tick | marks the chunk done, lists its plants |
| [ChunkPlants](../components/ChunkPlants.md) | observe | signal | destroys the plants with the chunk |
| [Transform](../components/Transform.md) | create | tick | plant pose |
| [Plant](../components/Plant.md) | create, destroy | tick, signal | species; destroyed with the chunk |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [VegetationLibrary](../components/VegetationLibrary.md) | create, read | init, tick | selection, species heights |

## Side effects

- Creates plant entities; destroys them with their chunk.
- Log: the selection in init, a warning per unknown species id.

## Order and dependencies

- After [ChunkGenerator](ChunkGenerator.md), whose volumes it reads.
- Scene: `vegetation_test` (`per_chunk: ${per_chunk}` 40, `max_species: ${max_species}` 6, `seed: ${veg_seed}`, trees).

## Tests

- `VEG.2 scattered plants stand on the surface and repeat for a seed and go with their chunk` (`tests/unit/vegetation.cpp`).
- Capture `lighting_volumes` (scene `vegetation_test`).
