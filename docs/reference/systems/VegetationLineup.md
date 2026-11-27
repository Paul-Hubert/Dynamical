# VegetationLineup

| | |
|---|---|
| Class | `dy::VegetationLineupSys` (`src/logic/vegetation/vegetation_scatter.h`, `src/logic/vegetation/vegetation_scatter.cpp`) |
| Registered | `src/logic/vegetation/vegetation_scatter.cpp` (`registerVegetation`) — scope Host, needs renderer no |
| Params | `categories` / `species` / `max_species` / `seed`: the selection, as `VegetationScatter`; `origin` ([x, z], [0, -40]): middle of the row; `spacing` (float, 4): gap between two crowns; `lods` (bool, false): behind each plant one copy held at each level of detail, and one drawn from the baked volume |
| Runs | host pre; only init does anything. Needs `ChunkGenerator`'s preinit (its `TerrainGenerator`) before its init |

## Purpose

One plant of each selected species in a row on the terrain at the spawn of `vegetation_test`, to compare species side
by side (and their levels of detail). The positions are logged.

## Behaviour

**Constructor**: reads `spacing`, `lods`, `origin` (array of 2) and the selection.

**init**:

1. `vegetationLibrary(reg)`; `selectSpecies` (as `VegetationScatter`). Returns when no species or no
   `std::shared_ptr<TerrainGenerator>` in the context.
2. The row's width is the sum of `2 radius + spacing` of the species; x starts at `origin.x - width / 2`.
3. For each species (x advanced by `radius + spacing / 2` before and after): rows `0..lods + 1` when `lods` (else row 0
   only), row r at z = `origin.z - r (2 radius + spacing)`. The height is the ground under the point from the density
   function itself (`groundHeight`: two columns of 30 samples around the heightfield guess, the highest crossing), or
   `surfaceHeight` when none is found; this works before any chunk is loaded.
4. Each plant: a new entity with `Transform(position)` and `Plant { species, lod }` where lod is -1 for row 0 (by
   distance), `row - 1` for the held copies, `Plant::volume` for the last row with `lods`. An info log per plant gives
   species, level or volume, position (and the height for row 0).

**tick**: nothing.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `VegetationLibrary` | context | RW | `vegetationLibrary()` (emplace and load) |
| `TerrainGenerator` | context | R | find |
| `Transform` | component | W | create_entity, emplace |
| `Plant` | component | W | emplace |

## Side effects

- Creates plant entities once, never destroyed by this system; logs them.

## Interactions

- `VegetationPass` draws them; the plants are not tied to a chunk.

## Tests and scenes

No unit test; the scene `vegetation_test`.
