# src/renderer/terrain

The GPU side of the terrain: the marching cubes system that meshes the chunks on the GPU, the per-chunk layers of the
2D array images (soil maps, grass heights), and the soil maps themselves.

## Files

| File | What |
|---|---|
| `terrain_sys.h`, `terrain_sys.cpp` | `TerrainSys` (registered `Terrain`), `TerrainVertex` (32 bytes: position, octahedral normal, curve), `ChunkGPU`, `ChunkReady`, `ChunkTriangles`, `TerrainBuffers` |
| `chunk_layers.h` | `ChunkLayers`: which layer of a 2D array holds a chunk's map; given when the chunk gets its mesh, re-baked by key (bounded per frame), recycled `NUM_FRAMES + 1` frames later |
| `soil_maps.h`, `soil_maps.cpp` | `SoilMaps` (bakes `SoilField` maps into a 67² RGBA8 array, binding 2), `SoilLayers` context variable |

## Main types and entry points

- `TerrainSys::init`, `tick`; constants `max_per_frame` 8, `max_slots` 2048, `max_triangles` 32768.
- `ChunkLayers::update(reg, slots, key, max_rebakes, bake)`, `layer(slot, entity)`.
- `SoilMaps::update()`, `SoilLayers::layer(slot, entity)`.

## Components and context variables defined here

`ChunkGPU` (component), `ChunkReady` (tag), `ChunkTriangles` (component), `TerrainBuffers` (context), `SoilLayers` (context).

## Docs

[Terrain](../systems/Terrain.md), [renderer.soil_maps](../systems/renderer.soil_maps.md)
