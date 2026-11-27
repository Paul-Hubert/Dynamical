# src/logic/vegetation

The SpeedTree vegetation library as the simulation sees it (species, sizes, levels of detail), the forests that put
plants on the chunks, and the test scattering and lineup of the `vegetation_test` scene.

## Files

| File | What |
|---|---|
| `vegetation.h`, `vegetation.cpp` | `Plant` (component), `VegetationLod`, `VegetationMaterial`, `VegetationSpeciesDef`, `VegetationVertex` (28 bytes), `VegetationLibrary` (context: `library.json` index, `loadSpecies`, `loadGeometry`), `vegetationDirectory`, `vegetationLibrary(reg)`, `VegetationPreload`, `VegetationStats` (contexts) |
| `forest.h`, `forest.cpp` | `ForestParams`, `ForestField` (cover and stand on an 8 m lattice from patch noise and land slope), `ForestLayer`, `ForestDefinition` (parse of `*.forest.json`), `ForestCandidate`, `forestCandidates`, `ChunkForest` (component), `ForestSys`, `registerForest` |
| `vegetation_scatter.h`, `vegetation_scatter.cpp` | `ChunkPlants` (component), `VegetationScatterSys`, `VegetationLineupSys`, species selection shared by both, `registerVegetation` |

## Main types and entry points

- `vegetationLibrary(reg)` loads `resources/vegetation` (or the source tree's) into the context on first use.
- Plants are `Transform` + `Plant` entities; `VegetationPass` (renderer) draws them. Plants of a chunk are listed in
  `ChunkForest` / `ChunkPlants` on the chunk entity and destroyed by an `on_destroy` hook with it.
- `forestCandidates` depends only on the field, the layer and the cell: the same plants whatever chunk asks.

## Systems defined here

[Forest](../systems/Forest.md), [VegetationScatter](../systems/VegetationScatter.md),
[VegetationLineup](../systems/VegetationLineup.md).

Tests: `VEG.1`, `VEG.2` (`tests/unit/vegetation.cpp`), `FOREST.1` to `FOREST.3` (`tests/unit/forest.cpp`).
