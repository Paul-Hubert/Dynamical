# src/logic/terrain

The marching cubes world on the CPU side: the chunk components and their lifecycle, the density function, the CPU marching cubes used by physics and tools, the curvature of the ground, the soil patches baked per chunk, and the relief of the ground textures. No systems: the chunk systems are in [src/logic/systems](../systems/README.md), the GPU meshing in `src/renderer/terrain`.

## Files

| File | Content |
|---|---|
| [`chunk.h`](../../../../../../src/logic/terrain/chunk.h) | `chunk::` constants (cubes of 4 m, 64 a side, 256 m chunks, 67³ samples with a border of one, `[x][z][y]` layout, `index`, `samplePosition`); components `ChunkC`, `ChunkVolume`, `ChunkEmpty`; tags `ChunkGenerating`, `ChunkGenerated`, `ChunkMeshPending`, `ChunkDestroying`; `ChunkMap`; `IVec3Hash` |
| [`terrain_generator.h`](../../../../../../src/logic/terrain/terrain_generator.h), [`.cpp`](../../../../../../src/logic/terrain/terrain_generator.cpp) | `TerrainGenerator`: FastNoise2 heightfield (5 octaves) plus 3D overhang noise (3 octaves); `generate` (a chunk), `sample` (any box of the grid: chunks and colliders get the same values), `surfaceHeight`, `surfaceHeights` |
| [`marching_cubes.h`](../../../../../../src/logic/terrain/marching_cubes.h), [`.cpp`](../../../../../../src/logic/terrain/marching_cubes.cpp) | CPU `MarchingCubes` with the GPU's table (`resources/mclookup.bin`) and corner order, vertices shared per crossed edge (for Jolt's internal edges); `vertexNormal` mirrors `marchingcubes.comp.glsl`; `IndexedMesh` |
| [`ground_curve.h`](../../../../../../src/logic/terrain/ground_curve.h) | `groundCurve`: second derivatives of the ground height (xx, xz, zz) from the density differences, mirrored by the compute shader (the `curve` of `TerrainVertex`, used by the grass see-through) |
| [`soil.h`](../../../../../../src/logic/terrain/soil.h), [`.cpp`](../../../../../../src/logic/terrain/soil.cpp) | `SoilParams`, `SoilField`: patches of mud, stones and sand from world-anchored Perlin fractals, baked per chunk in a 67² RGBA map (distance into each kind, grass height); `soilKey`, `sampleSoilMap`, `soil::grassHeight` |
| [`ground_relief.h`](../../../../../../src/logic/terrain/ground_relief.h), [`.cpp`](../../../../../../src/logic/terrain/ground_relief.cpp) | the height map of a ground texture built as a tile of triangles and the grass rays baked on it (`groundReliefModel`, `bakeGroundRelief`, `groundReliefKey`) |

## Systems

None defined here. The chunk components are made and read by [ChunkManager](../../../../systems/ChunkManager.md), [ChunkGenerator](../../../../systems/ChunkGenerator.md), [TerrainColliders](../../../../systems/TerrainColliders.md), [Forest](../../../../systems/Forest.md), [VegetationScatter](../../../../systems/VegetationScatter.md), and the renderer's `Terrain` system.

## Components and context variables defined here

- Components: [ChunkC](../../../../components/ChunkC.md), [ChunkVolume](../../../../components/ChunkVolume.md), [ChunkEmpty](../../../../components/ChunkEmpty.md).
- Tags: [ChunkGenerating](../../../../components/ChunkGenerating.md), [ChunkGenerated](../../../../components/ChunkGenerated.md), [ChunkMeshPending](../../../../components/ChunkMeshPending.md), [ChunkDestroying](../../../../components/ChunkDestroying.md).
- Context: [ChunkMap](../../../../components/ChunkMap.md), [TerrainGenerator](../../../../components/TerrainGenerator.md) (as `std::shared_ptr`).
- `SoilParams` is a field of [RenderSettings](../../../../components/RenderSettings.md) (`soil_params`).

## How it fits

- A chunk goes `ChunkC` (ChunkManager) → `ChunkGenerating` → `ChunkGenerated` + `ChunkVolume` + `ChunkMeshPending` or `ChunkEmpty` (ChunkGenerator) → meshed on the GPU (renderer `Terrain`, which removes `ChunkMeshPending`) → `ChunkDestroying` (ChunkManager) → destroyed (renderer `Terrain`).
- [src/physics](../../physics/README.md) meshes collider cells with `MarchingCubes` on `TerrainGenerator::sample` or the chunk volumes; the agents' `GroundField` (`src/logic/agents`) and the herds use the same generator.
- The renderer bakes `SoilField` maps per chunk (`SoilMaps`) and the relief at startup (`terrain_pass.cpp`); the grass reuses `soil::grassHeight`.

## Design docs

- [docs/ground.md](../../../../../ground.md) (soil maps), [docs/ground-relief.md](../../../../../ground-relief.md) (relief), [docs/port-mc-grass-gltf-vr-jolt.md](../../../../../port-mc-grass-gltf-vr-jolt.md) (the port of the marching cubes world).
