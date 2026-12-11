---
title: "src/logic/vegetation"
kind: folder
generated: tools/gen_reference.py
---
# `src/logic/vegetation/`

The SpeedTree vegetation library and the systems that put plants in the world: forests from a world-anchored field (Forest), test scattering (VegetationScatter) and a side-by-side lineup (VegetationLineup).

## How it fits together

`VegetationLibrary` (context variable, loaded on first use from `resources/vegetation/library.json`, else the source tree) indexes the 80 species; `loadSpecies` / `loadGeometry` read a species' materials, levels of detail and 28-byte vertices for `VegetationPass`. A plant in the world is an entity with `Transform` + `Plant` (species index, optional forced LOD or volume).

`Forest` reads a forest definition (`resources/forest/tautavel.forest.json`: stands and layers), builds the `ForestField` (cover and stand on an 8 m lattice from patch noise and the heightfield's slope) and plants each generated chunk once from world-anchored jittered grids (`forestCandidates`), so plants do not depend on load order; it publishes `std::shared_ptr<ForestField>` (herds, camera walks) and `VegetationPreload`. `VegetationScatter` drops random plants of selected species per chunk; `VegetationLineup` lines one of each species (and copies per LOD) at the spawn. Plants of a chunk are listed in `ChunkForest` / `ChunkPlants` and destroyed with it through on_destroy hooks. `VegetationStats` is written by `VegetationPass`.

## Files

| File | Role |
|---|---|
| [`forest.cpp`](../../../src/logic/vegetation/forest.cpp) | `ForestField`, `ForestDefinition::parse`, `forestCandidates`, `ForestSys` ("Forest"), `registerForest` |
| [`forest.h`](../../../src/logic/vegetation/forest.h) | `ForestParams`, `ForestField`, `ForestLayer`, `ForestDefinition`, `ForestCandidate`, `ChunkForest`, `ForestSys` |
| [`vegetation.cpp`](../../../src/logic/vegetation/vegetation.cpp) | library loading (`vegetationDirectory`, `vegetationLibrary`, `load`, `loadSpecies`, `loadGeometry`) |
| [`vegetation.h`](../../../src/logic/vegetation/vegetation.h) | `Plant`, `VegetationLod`, `VegetationMaterial`, `VegetationSpeciesDef`, `VegetationVertex`, `VegetationLibrary`, `VegetationPreload`, `VegetationStats` |
| [`vegetation_scatter.cpp`](../../../src/logic/vegetation/vegetation_scatter.cpp) | `VegetationScatterSys`, `VegetationLineupSys`, species selection, ground height helpers, `registerVegetation` |
| [`vegetation_scatter.h`](../../../src/logic/vegetation/vegetation_scatter.h) | `ChunkPlants`, `VegetationScatterSys`, `VegetationLineupSys` |

## Systems implemented here

- [Forest](../systems/Forest.md): Plants forests in patches on the gentle land of each generated chunk (Plant entities of the vegetation library), and publishes the ForestField and the species to preload.
- [VegetationLineup](../systems/VegetationLineup.md): Places one plant of each selected species in a row on the terrain at init, to compare species (and their levels of detail) side by side.
- [VegetationScatter](../systems/VegetationScatter.md): Test scattering: a few random plants of selected vegetation-library species on every chunk crossing the surface, deterministic per seed and chunk.

## Components and context types defined here

- [`ChunkForest`](../components/ChunkForest.md) (component): On a chunk: the plants Forest put on it; they are destroyed with the chunk.
- [`ChunkPlants`](../components/ChunkPlants.md) (component): On a chunk: the plants VegetationScatter scattered on it; destroyed with the chunk.
- [`ForestField`](../components/ForestField.md) (context): Where the forests are: cover 0..1 and kind of forest (stand) over the world, from patch noise and the land's slope.
- [`Plant`](../components/Plant.md) (component): A plant of the vegetation library next to a Transform (uniform scale); drawn by VegetationPass.
- [`VegetationLibrary`](../components/VegetationLibrary.md) (context): Index of resources/vegetation (80 SpeedTree species): ids, names, categories, sizes, levels of detail.
- [`VegetationPreload`](../components/VegetationPreload.md) (context): Species the vegetation pass loads before any plant uses them.
- [`VegetationStats`](../components/VegetationStats.md) (context): Counters of VegetationPass for the debug menu and captures.

