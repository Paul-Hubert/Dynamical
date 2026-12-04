# src/renderer/terrain

The terrain on the GPU: the marching cubes meshes of the chunks, and the per-chunk maps the passes read.

## Files

| File | What it is |
|---|---|
| [`terrain_sys.h`](../../../../../../src/renderer/terrain/terrain_sys.h), [`terrain_sys.cpp`](../../../../../../src/renderer/terrain/terrain_sys.cpp) | `TerrainSys`, the [Terrain](../../../../systems/Terrain.md) system: marching cubes dispatches in the compute command buffer, 2048 slots of vertex buffer + indirect command, chunk destruction, triangle count readback. Defines `TerrainVertex` (32 bytes: position, octahedral normal, ground curvature), `ChunkGPU`, `ChunkReady`, `ChunkTriangles`, `TerrainBuffers` |
| [`chunk_layers.h`](../../../../../../src/renderer/terrain/chunk_layers.h) | `ChunkLayers`: which layer of a 2D array image holds the map of each chunk slot; `update()` bakes a layer for every `ChunkGPU` + `ChunkReady` chunk without one, and up to `max_rebakes` stale ones (key changed), retires layers `NUM_FRAMES + 1` frames after a chunk goes; `layer(slot, entity)` is safe from the recording threads. Used by `SoilMaps` and `GrassPass` |
| [`soil_maps.h`](../../../../../../src/renderer/terrain/soil_maps.h), [`soil_maps.cpp`](../../../../../../src/renderer/terrain/soil_maps.cpp) | `SoilMaps`: the soil field (`logic/terrain/soil.h`) baked per chunk into a 67 x 67 RGBA8 layer (view set binding 2); context variable `SoilLayers` for the passes |

## Data flow

```
ChunkGenerator (logic)   ChunkVolume + ChunkMeshPending
        |
TerrainSys (post tick)   staging ring -> marchingcubes.comp -> vertex buffer[slot], indirect[slot]
        |                ChunkGPU{slot}, ChunkReady; with rays, 3 frames later ChunkTriangles
        v
Renderer::render         SoilMaps::update      -> soil layer of the chunk      (SoilLayers)
                         GrassPass::update     -> height map layer of the chunk
                         RayScene::update      -> acceleration structure       (ChunkLit)
                         TerrainPass / GrassPass record: drawIndirect per ChunkReady chunk
```

`TerrainVertex` layout (`terrainVertexAttributes()` in `passes/terrain_pass.cpp`): location 0 `pos` (vec3), 1 `normal` (vec2, octahedral, the area-weighted sum of the triangles around the vertex), 2 `curve` (vec3: second derivatives xx, xz, zz of the ground height). Meshes are triangle lists without indices; the indirect command's `vertexCount` is the vertex count.

## Systems, components, context variables

- System: [Terrain](../../../../systems/Terrain.md).
- Components: [ChunkGPU](../../../../components/ChunkGPU.md), [ChunkReady](../../../../components/ChunkReady.md), [ChunkTriangles](../../../../components/ChunkTriangles.md).
- Context variables: [TerrainBuffers](../../../../components/TerrainBuffers.md), [SoilLayers](../../../../components/SoilLayers.md).

`SoilMaps` (not a system, owned by the `Renderer`, always there) reads `ChunkGPU`, `ChunkReady`, `ChunkC`, `RenderSettings` (`soil`, `soil_params`) and `TerrainBuffers`, and creates, rewrites and erases `SoilLayers`.

## Around it

Parent: [src/renderer](../README.md). Chunk entities and their volumes come from `src/logic/terrain` (`ChunkC`, `ChunkVolume`, `ChunkMeshPending`, `ChunkDestroying`, `ChunkGenerating` in `chunk.h`); the CPU marching cubes (`logic/terrain/marching_cubes.cpp`) mirrors the shader for physics. Docs: [ground](../../../../../ground.md), [grass height map](../../../../../grass/11-height-map.md).
