---
title: "src/logic/grass"
kind: folder
generated: tools/gen_reference.py
---
# `src/logic/grass/`

The CPU side of the grass (in dynamical_sim, no registry access): plant tile models of ten kinds, the ray baker and its file format, the CPU mirror of the shader lookup, texture packing (BC1/BC4), the meadow height noise and the species choice and top-of-plants field.

## How it fits together

Flow: `generateGrassTile(GrassModelParams)` (grass_model) -> `bakeGrass` / `bakeGrassModel` (grass_bake, `GrassTracer` against the tile repeated to infinity) -> `GrassRaycast` saved as `resources/grass_raycast_<kind>.bin` -> `makeGrassTextures` / `makeGrassColour` (grass_textures) -> uploaded by `pass:grass`. `TerrainPass` reuses the baker for the ground relief (logic/terrain/ground_relief). `GrassTopField` (grass_species, with `GrassHeightField` of grass_height) is baked per chunk by `GrassPass::update` into the height maps the shell reads; `bakeSpeciesNoise` is the species texture. `lookupGrass`, `grassSpeciesAt`, `grassSeeThrough` mirror grass.frag.glsl for tests (GRASS.* in tests/unit/grass.cpp, tests/unit/grass_textures.cpp) and `tools/raycast`. Its parameter structs (`GrassSpeciesParams`, `GrassHeightParams`) are fields of `RenderSettings::Grass`; it defines no component or context variable.

## Files

| File | Role |
|---|---|
| [`grass_bake.cpp`](../../../src/logic/grass/grass_bake.cpp) | GrassTracer (grid-accelerated ray/triangle tests), bakeGrass/bakeGrassModel (oblique rays at 4 elevations + top rays, height/normal/id/colour), keys, save/load, mip chains, CPU lookup mirror (lookupGrass, samplers, encoders), grassSeeThrough |
| [`grass_bake.h`](../../../src/logic/grass/grass_bake.h) | GrassTracer, GrassBakeParams (192², 72/56/48/28 azimuths), GrassRaycast layout, GrassLookup and declarations |
| [`grass_height.cpp`](../../../src/logic/grass/grass_height.cpp) | GrassHeightField: FastNoise2 octaves of the meadow height, per-chunk 65² bake, sampleGrassHeightMap |
| [`grass_height.h`](../../../src/logic/grass/grass_height.h) | GrassHeightParams, grass_height:: constants, GrassHeightField declaration |
| [`grass_model.cpp`](../../../src/logic/grass/grass_model.cpp) | generateGrassTile for the ten GrassKinds (ribbons, tubes, spindles, leaflets), plant ids by best-candidate order, part colours; kind table and names |
| [`grass_model.h`](../../../src/logic/grass/grass_model.h) | GrassKind, GrassPart, GrassKindInfo, GrassModel, GrassModelParams |
| [`grass_species.cpp`](../../../src/logic/grass/grass_species.cpp) | bakeSpeciesNoise, grassSpeciesAt (the four best kinds, keep, tall, canopy, fade, stunted), GrassTopField bake/sample, keys |
| [`grass_species.h`](../../../src/logic/grass/grass_species.h) | GrassSpeciesParams, grass_species:: constants (mirrored in grass.frag.glsl), GrassSpecies, GrassTopParams, GrassTopField |
| [`grass_textures.cpp`](../../../src/logic/grass/grass_textures.cpp) | BC4/BC1 encode/decode, makeGrassTextures (height, normal, id split, mips, blocks), makeGrassColour, compressedGrassRaycast |
| [`grass_textures.h`](../../../src/logic/grass/grass_textures.h) | GrassTexture, GrassTextures and declarations |

