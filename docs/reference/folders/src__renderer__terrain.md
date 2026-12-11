---
title: "src/renderer/terrain"
kind: folder
generated: tools/gen_reference.py
---
# `src/renderer/terrain/`

Terrain on the GPU: the `Terrain` system (TerrainSys) that turns chunk densities into meshes with the marching cubes compute shader and manages mesh slots, the soil maps of the chunks, and the chunk->layer tables shared with the grass height maps.

## How it fits together

`TerrainSys` (registered system `Terrain`, post tick; terrain_sys.cpp) uploads `ChunkVolume` densities of `ChunkMeshPending` chunks nearest the Camera (8 a frame) to a staging ring, records marching cubes into the compute command buffer, emplaces `ChunkGPU` + `ChunkReady`, removes `ChunkMeshPending`/`ChunkTriangles`, reads back triangle counts into `ChunkTriangles` with ray tracing, destroys `ChunkDestroying` chunks and frees their slots NUM_FRAMES + 1 frames later; it publishes `TerrainBuffers`. `SoilMaps` (renderer helper) bakes a soil map per ready chunk into a layer tracked by `ChunkLayers` and publishes `SoilLayers`; `GrassPass` uses another `ChunkLayers` for its height maps. Note: the `Terrain` system's own reference entry is not part of this folder's pass/renderer entries.

## Files

| File | Role |
|---|---|
| [`chunk_layers.h`](../../../src/renderer/terrain/chunk_layers.h) | ChunkLayers: per TerrainSys slot which layer of a 2D array holds a chunk's map; bakes new chunks, a few stale ones a frame, retires layers for NUM_FRAMES + 1 frames |
| [`soil_maps.cpp`](../../../src/renderer/terrain/soil_maps.cpp) | SoilMaps: soil-map array image, per-chunk bake of SoilField and upload |
| [`soil_maps.h`](../../../src/renderer/terrain/soil_maps.h) | SoilLayers context variable and SoilMaps declaration |
| [`terrain_sys.cpp`](../../../src/renderer/terrain/terrain_sys.cpp) | TerrainSys (`Terrain` system): marching cubes pipeline, slots, staging, dispatch per chunk, triangle count readback, chunk destruction |
| [`terrain_sys.h`](../../../src/renderer/terrain/terrain_sys.h) | TerrainVertex, ChunkGPU, ChunkReady, ChunkTriangles, TerrainBuffers and TerrainSys declaration (max_slots 2048, max_triangles 32768, 8 a frame) |

## Systems implemented here

- [Terrain](../systems/Terrain.md): Meshes chunk densities on the GPU with the marching cubes compute shader, owns the per-chunk vertex buffers and indirect draws, and destroys unloaded chunk entities.
- [renderer:SoilMaps](../systems/renderer_SoilMaps.md): Bakes the soil map (mud, stones, sand, grass height next to patches) of each meshed chunk into a layer of a 2D array image (set 0 binding 2) and publishes the chunk->layer table as the SoilLayers context variable.

## Components and context types defined here

- [`ChunkGPU`](../components/ChunkGPU.md) (component): GPU mesh slot of a chunk (vertex buffer + indirect draw command in TerrainBuffers).
- [`ChunkReady`](../components/ChunkReady.md) (tag): The chunk's mesh was computed in a submitted compute batch: drawable.
- [`ChunkTriangles`](../components/ChunkTriangles.md) (component): Triangle count of the chunk's mesh, read back from the GPU a few frames later (ray tracing only).
- [`SoilLayers`](../components/SoilLayers.md) (context): Where the passes find the soil map of a chunk (layer of a 2D array image) while they record.
- [`TerrainBuffers`](../components/TerrainBuffers.md) (context): GPU buffers of the chunk meshes, read by the terrain and grass passes.

