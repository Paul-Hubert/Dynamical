---
title: "src/logic/terrain"
kind: folder
generated: tools/gen_reference.py
---
# `src/logic/terrain/`

The marching cubes world on the CPU side: chunk layout and lifecycle tags, the TerrainGenerator density function, CPU marching cubes (colliders, tests), ground curvature, soil patches and ground relief baking.

## How it fits together

`chunk.h` fixes the grid: chunks of 64^3 cubes of 4 m, densities sampled on 67^3 points (one sample border), `[x][z][y]` layout, > 0 solid; the `ChunkC`, `ChunkVolume`, `ChunkEmpty` components, the lifecycle tags (`ChunkGenerating`, `ChunkGenerated`, `ChunkMeshPending`, `ChunkDestroying`) and the `ChunkMap` context variable.

`TerrainGenerator` (FastNoise2 FBm heightfield + 3D overhang noise, seed 1337) is the one density function: chunks (`ChunkGenerator`), physics colliders (`TerrainColliders` via `sample`), ground fields of agents, forests and cameras (`surfaceHeight`) all read it, so everything agrees. `MarchingCubes` meshes densities on the CPU with shared vertices (Jolt `MeshShape` colliders) using the same table as `marchingcubes.comp.glsl`, and gives the reference `vertexNormal`; `groundCurve` (header-only) the second derivatives of the ground height, mirrored in the shader.

`SoilField` (`soil.*`) bakes per-chunk RGBA maps of mud / stones / sand patches and grass height (uploaded by `SoilMaps` in the renderer); `ground_relief.*` builds height-map tiles of the soil textures as geometry and bakes grass-style rays on them for `terrain.frag.glsl`.

## Files

| File | Role |
|---|---|
| [`chunk.h`](../../../src/logic/terrain/chunk.h) | chunk constants and indexing, `ChunkC`, `ChunkVolume`, `ChunkEmpty`, lifecycle tags, `ChunkMap` |
| [`ground_curve.h`](../../../src/logic/terrain/ground_curve.h) | `groundCurve`: second derivatives of the ground height from density differences (mirrored by the marching cubes shader) |
| [`ground_relief.cpp`](../../../src/logic/terrain/ground_relief.cpp) | ground relief: height texture -> triangle tile, key, bake of the relief rays |
| [`ground_relief.h`](../../../src/logic/terrain/ground_relief.h) | `GroundReliefParams`, `groundReliefModel`, `groundReliefKey`, `bakeGroundRelief` |
| [`marching_cubes.cpp`](../../../src/logic/terrain/marching_cubes.cpp) | CPU marching cubes with shared vertices and the vertex normal reference |
| [`marching_cubes.h`](../../../src/logic/terrain/marching_cubes.h) | `IndexedMesh`, `MarchingCubes` |
| [`soil.cpp`](../../../src/logic/terrain/soil.cpp) | `SoilField`: Perlin fractal patches, thresholds from `cover`, distances, per-chunk map baking |
| [`soil.h`](../../../src/logic/terrain/soil.h) | `SoilParams`, `soil::` map layout constants, `SoilField`, `sampleSoilMap` |
| [`terrain_generator.cpp`](../../../src/logic/terrain/terrain_generator.cpp) | `TerrainGenerator`: noise setup, `sample`, `generate`, `surfaceHeight(s)` |
| [`terrain_generator.h`](../../../src/logic/terrain/terrain_generator.h) | `TerrainGenerator` (context variable `std::shared_ptr<TerrainGenerator>`) |

## Systems implemented here

- [ChunkGenerator](../systems/ChunkGenerator.md): Fills new chunks with marching cubes densities from the TerrainGenerator on the taskflow executor, nearest chunks first.

## Components and context types defined here

- [`ChunkC`](../components/ChunkC.md) (component): A marching cubes chunk: its integer chunk coordinates.
- [`ChunkDestroying`](../components/ChunkDestroying.md) (tag): The chunk is out of view distance; destroyed once the GPU and the workers are done with it.
- [`ChunkEmpty`](../components/ChunkEmpty.md) (component): Every sample of the chunk is on the same side of the surface: nothing to mesh.
- [`ChunkGenerated`](../components/ChunkGenerated.md) (tag): Generation is done: the chunk holds a ChunkVolume or a ChunkEmpty.
- [`ChunkGenerating`](../components/ChunkGenerating.md) (tag): The chunk's densities are being computed on a worker thread.
- [`ChunkMap`](../components/ChunkMap.md) (context): Chunk coordinates to chunk entity, for the chunks currently loaded.
- [`ChunkMeshPending`](../components/ChunkMeshPending.md) (tag): The chunk waits for a marching cubes dispatch.
- [`ChunkVolume`](../components/ChunkVolume.md) (component): Density samples of a chunk that crosses the surface.
- [`TerrainGenerator`](../components/TerrainGenerator.md) (context): Density function of the marching cubes world: a FastNoise2 heightfield plus 3D noise for overhangs.

