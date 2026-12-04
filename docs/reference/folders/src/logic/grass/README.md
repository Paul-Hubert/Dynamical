# src/logic/grass

The grass without blade geometry, CPU side: the tiles of plants the rays are baked against, the baker and its file, the textures the grass pass uploads, the species of plants and where they grow, the height of the grass over the world, and a CPU mirror of the shader's lookup for the tests and tools. No systems and no ECS types: the renderer's `GrassPass` uses all of it.

## Files

| File | Content |
|---|---|
| [`grass_model.h`](../../../../../../src/logic/grass/grass_model.h), [`.cpp`](../../../../../../src/logic/grass/grass_model.cpp) | `GrassKind` (meadow and nine plants), `GrassPart`, `GrassKindInfo`, `GrassModel` (a 1 x 1 tile of triangles with ids and colours), `GrassModelParams`, `generateGrassTile`, `grassTileSites` (best-candidate order of plant ids), `writeGrassObj` |
| [`grass_bake.h`](../../../../../../src/logic/grass/grass_bake.h), [`.cpp`](../../../../../../src/logic/grass/grass_bake.cpp) | `GrassTracer` (rays against the tile repeated to infinity), the 4 elevations, `GrassBakeParams`, `GrassRaycast` (oblique and top rays, colour maps), `bakeGrass`, `bakeGrassModel`, `grassBakeKey`, save / load of `grass_raycast_<kind>.bin`, `rgbaMipChain`, normal and colour encodings, the CPU lookup `lookupGrass`, `grassSeeThrough` |
| [`grass_textures.h`](../../../../../../src/logic/grass/grass_textures.h), [`.cpp`](../../../../../../src/logic/grass/grass_textures.cpp) | BC4 / BC1 encoders and decoders, `GrassTextures` (height apart from normal, id, colour), `makeGrassTextures`, `makeGrassColour`, `compressedGrassRaycast` |
| [`grass_species.h`](../../../../../../src/logic/grass/grass_species.h), [`.cpp`](../../../../../../src/logic/grass/grass_species.cpp) | `GrassSpeciesParams`, the repeating noise texture (`bakeSpeciesNoise`), `grassSpeciesAt` (the four kinds of a place, densities, heights; mirrors `species()` of `grass.frag.glsl`), `GrassTopField` (top of the plants per chunk for the shell), `grassTopKey` |
| [`grass_height.h`](../../../../../../src/logic/grass/grass_height.h), [`.cpp`](../../../../../../src/logic/grass/grass_height.cpp) | `GrassHeightParams`, `GrassHeightField` (octaves of Perlin noise: how tall the meadow is), the 65² map per chunk, `grassHeightKey`, `sampleGrassHeightMap` |

## Systems

None.

## Components and context variables defined here

None. `GrassHeightParams` and `GrassSpeciesParams` are fields of `RenderSettings::Grass` ([RenderSettings](../../../../components/RenderSettings.md)).

## How it fits

- `dynamical` bakes `resources/grass_raycast_<kind>.bin` in the run directory when it is missing or its key is stale; `GrassPass` (`src/renderer/passes/grass_pass.cpp`) loads them into array images, bakes the height maps per chunk slot and the species noise texture.
- [src/logic/terrain](../terrain/README.md) reuses the baker for the relief of the ground textures (`bakeGrassModel`) and the soil maps shorten the grass.
- `tools/raycast` (`-DDYNAMICAL_BUILD_TOOLS=ON`) bakes ahead, writes OBJs, previews with `lookupGrass`, and compares with ray tracing.

## Design docs

- [docs/grass.md](../../../../../grass.md) and [docs/grass/plan.md](../../../../../grass/plan.md), one doc per feature: [11-height-map](../../../../../grass/11-height-map.md), [12-elevations](../../../../../grass/12-elevations.md), [13-plants](../../../../../grass/13-plants.md), [13-see-through](../../../../../grass/13-see-through.md), [14-colour-map](../../../../../grass/14-colour-map.md), [15-species](../../../../../grass/15-species.md).
- Tests `GRASS.*` (`tests/unit/grass.cpp`, `tests/unit/grass_textures.cpp`).
