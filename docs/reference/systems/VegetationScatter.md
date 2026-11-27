# VegetationScatter

| | |
|---|---|
| Class | `dy::VegetationScatterSys` (`src/logic/vegetation/vegetation_scatter.h`, `src/logic/vegetation/vegetation_scatter.cpp`) |
| Registered | `src/logic/vegetation/vegetation_scatter.cpp` (`registerVegetation`) — scope Host, needs renderer no |
| Params | `per_chunk` (int, 6): draws per chunk; `seed` (uint, 1); `scale` ([min, max], [0.8, 1.2]); `max_slope` (float, 35): degrees; `categories` (array, `["tree"]`): every species of these categories, or `species` (array of ids): exactly these; `max_species` (int, 0: no limit): keeps that many, picked with `seed` |
| Runs | host pre, after `ChunkGenerator` |

## Purpose

Test scattering (scene `vegetation_test`): a few random plants of the selected species on every chunk crossing the
surface, to look at the species in the world. Deterministic for a seed, whatever the order chunks load in.

## Behaviour

**Constructor**: reads the params; `species`, `categories`, `max_species`, `seed` form the selection, which
`VegetationLineup` reads the same way (the same params pick the same species).

**preinit**: creates the `Plant` and `ChunkPlants` storages and connects `onChunkPlantsDestroyed` to
`on_destroy<ChunkPlants>`.

**init**: `vegetationLibrary(reg)` loads the library on first use. `selectSpecies`: the ids of `species` when it is a
non-empty array (unknown ids: a warning); otherwise every species whose category is listed, and when `max_species` is
smaller than that, a partial Fisher-Yates with `std::mt19937(seed)` keeps `max_species` of them, sorted. Logs the
species kept.

**tick**: returns when no species or `per_chunk <= 0`. Every chunk with `ChunkC` + `ChunkVolume` and neither
`ChunkPlants` nor `ChunkDestroying` is scattered at once (no budget):

1. `ChunkPlants` is emplaced (empty); a volume of the wrong size stops there.
2. `std::mt19937(hash(chunk pos, seed))`. For each of `per_chunk` draws: x, z (sample coordinates over the chunk's
   cubes), species, yaw, scale, all drawn before any test so a plant does not depend on the ones before it.
3. The highest surface of the column inside the chunk's own cubes (densities bilinear in x and z); the normal from the
   heights one sample away on each side; rejected when no surface or `normal.y < cos(max_slope)`.
4. A plant entity: `Transform` on the surface, sunk by `min(0.02 height, 0.15) × scale × (1 + 4 (1 - normal.y))`, yaw,
   uniform scale; `Plant { species }`; recorded in `ChunkPlants`.

**on_destroy<ChunkPlants>**: destroys the chunk's plants still valid. **finish**: disconnects the hook.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `VegetationLibrary` | context | RW | `vegetationLibrary()` (emplace and load), get |
| `ChunkC` | component | R | view, get |
| `ChunkVolume` | component | R | view, get |
| `ChunkDestroying` | tag | R | view exclude |
| `ChunkPlants` | component | RW | view exclude, emplace, on_destroy hook (get) |
| `Plant` | component | W | storage, emplace |
| `Transform` | component | W | create_entity, emplace, destroy_entity (hook) |

## Side effects

- Creates plant entities on chunks and destroys them with the chunk; logs the species at init, warnings for unknown ids.

## Interactions

- `VegetationPass` draws the plants. `ChunkGenerator` provides the volumes, `TerrainSys` destroys the chunks.

## Tests and scenes

`VEG.2` (`tests/unit/vegetation.cpp`): scattered plants stand on the surface, repeat for a seed and go with their
chunk.
