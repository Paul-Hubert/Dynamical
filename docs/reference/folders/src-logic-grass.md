# src/logic/grass

The grass without blade geometry (docs/grass.md): the tiles of plants the rays are baked against, the baker, the
fields that say how tall the grass is and which kinds grow where, and the packing of the baked rays into textures. CPU
mirrors of the shaders for the tests and `tools/raycast`. No ECS types.

## Files

| File | What |
|---|---|
| `grass_model.h`, `grass_model.cpp` | `GrassKind` (meadow and nine plants), `GrassPart`, `GrassKindInfo`, `GrassModel` (a 1 x 1 tile of triangles with parts, colours, ids), `GrassModelParams`, `generateGrassTile`, `grassTileSites` (best-candidate plant ids), `writeGrassObj` |
| `grass_bake.h`, `grass_bake.cpp` | `GrassTracer` (rays against the tile repeated to infinity), elevations and reach, `GrassBakeParams`, `GrassRaycast` (oblique and top rays: hit height, normal, id, colour), `grassBakeKey`, `bakeGrass`, `bakeGrassModel`, save / load, `rgbaMipChain`, normal and colour encodings, `lookupGrass` (CPU mirror of `grass.frag.glsl`) |
| `grass_height.h`, `grass_height.cpp` | `GrassHeightParams`, `grassHeightKey`, `GrassHeightField` (octaves of Perlin noise: meadow height, baked per chunk), `sampleGrassHeightMap` |
| `grass_species.h`, `grass_species.cpp` | `GrassSpeciesParams`, `bakeSpeciesNoise`, `GrassSpecies`, `grassSpeciesAt` (the kinds of a place, as `species()` in the shader), `GrassTopParams`, `grassTopKey`, `GrassTopField` (top of the plants per chunk) |
| `grass_textures.h`, `grass_textures.cpp` | BC4 and BC1 encoders and decoders, `GrassTexture(s)`, `makeGrassTextures`, `makeGrassColour`, `compressedGrassRaycast` |

## Main types and entry points

`bakeGrass` / `loadGrassRaycast` (the `resources/grass_raycast_<kind>.bin` caches made by `GrassPass`), `GrassTopField`
and `GrassHeightField` (baked by `GrassPass::update`), `grassSpeciesAt`, `lookupGrass`.

## Systems defined here

None.

Tests: `GRASS.*` (`tests/unit/grass.cpp`, `tests/unit/grass_textures.cpp`).
