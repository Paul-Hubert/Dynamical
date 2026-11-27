# src/logic/terrain

The marching cubes world on the CPU side: chunk layout and lifecycle tags, the density function, CPU meshing for
physics, ground curvature, soil patches and the relief of the ground textures.

## Files

| File | What |
|---|---|
| `chunk.h` | `chunk::` constants (cubes of 4 m, 64 a side, 67³ samples with a border of one, `[x][z][y]` layout, `index`, `samplePosition`), `ChunkC`, `ChunkVolume`, `ChunkEmpty`, the tags `ChunkGenerating`, `ChunkGenerated`, `ChunkMeshPending`, `ChunkDestroying`, `IVec3Hash`, `ChunkMap` |
| `terrain_generator.h`, `terrain_generator.cpp` | `TerrainGenerator`: FastNoise2 FBm heightfield (5 octaves) plus 3D overhang noise; `generate` (a chunk, false without a surface), `sample` (any box of samples, identical for chunks and colliders), `surfaceHeight(s)` |
| `marching_cubes.h`, `marching_cubes.cpp` | `IndexedMesh`, `MarchingCubes`: the edge table of `resources/mclookup.bin`, meshing with shared vertices (for Jolt's internal edges), `vertexNormal` (area weighted, as the GPU shader) |
| `ground_curve.h` | `groundCurve`: second derivatives of the ground height (xx, xz, zz) from second differences of the density, mirrored by `marchingcubes.comp.glsl` |
| `soil.h`, `soil.cpp` | `SoilParams`, `soil::` constants, `SoilField` (mud, stones, sand patches from Perlin fractals, `distance`, `sample`, `threshold`, `bake` of a chunk's 67² RGBA map), `soilKey`, `sampleSoilMap` |
| `ground_relief.h`, `ground_relief.cpp` | `GroundReliefParams`, `groundReliefModel` (a texture's height map as a tile of triangles), `groundReliefKey`, `bakeGroundRelief` (grass rays baked on it) |

## Main types and entry points

- Chunk lifecycle: `ChunkManager` creates `ChunkC`; `ChunkGenerator` adds `ChunkGenerating`, then `ChunkGenerated` +
  `ChunkVolume` + `ChunkMeshPending` or `ChunkEmpty`; `TerrainSys` (renderer) meshes and removes `ChunkMeshPending`;
  `ChunkManager` tags `ChunkDestroying`; `TerrainSys` destroys the entity.
- `std::shared_ptr<TerrainGenerator>` is the context variable for densities and heights (host: `ChunkGenerator`,
  worlds: `WorldTerrain`).
- `SoilField` is used by the renderer's `SoilMaps` (docs/ground.md); the relief by `TerrainPass` (docs/ground-relief.md).

## Systems defined here

None (the chunk systems are in [src-logic-systems](src-logic-systems.md):
[ChunkManager](../systems/ChunkManager.md), [ChunkGenerator](../systems/ChunkGenerator.md)).

Tests: `TERRAIN.*` (`tests/unit/terrain_normals.cpp`), `SOIL.*` (`tests/unit/soil.cpp`), `RELIEF.*`
(`tests/unit/ground_relief.cpp`).
