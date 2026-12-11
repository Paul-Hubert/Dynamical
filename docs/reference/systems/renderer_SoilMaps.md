---
title: "renderer:SoilMaps"
kind: renderer
generated: tools/gen_reference.py
class: "SoilMaps"
scope: ""
---
# renderer:SoilMaps
Bakes the soil map (mud, stones, sand, grass height next to patches) of each meshed chunk into a layer of a 2D array image (set 0 binding 2) and publishes the chunk->layer table as the SoilLayers context variable.
| | |
|---|---|
| Kind | renderer |
| Class | `SoilMaps` |
| Needs renderer | yes |
| Sources | [`src/renderer/terrain/soil_maps.h:32`](../../../src/renderer/terrain/soil_maps.h#L32), [`src/renderer/terrain/soil_maps.cpp:17`](../../../src/renderer/terrain/soil_maps.cpp#L17), [`src/renderer/terrain/soil_maps.cpp:41`](../../../src/renderer/terrain/soil_maps.cpp#L41) |

## Functionality

**Construction** (src/renderer/terrain/soil_maps.cpp:17): a 67² RGBA8 2D array with min(2048 slots, maxImageArrayLayers) layers, cleared to 0 (no soil), its view and a clamp sampler published in `ctx.soil_view` / `ctx.soil_sampler`; emplaces `SoilLayers { ChunkLayers(layers) }`.

**update()** (line 41, main thread, before the passes): needs `RenderSettings` and `TerrainBuffers` (returns otherwise). Copies `RenderSettings::soil` into `SoilLayers::enabled`; rebuilds the `SoilField` when `soilKey(soil_params)` changes; then `SoilLayers::chunks.update(reg, slots, key, 16, bake)`: every `ChunkGPU` + `ChunkReady` chunk without a map gets a free layer baked with `SoilField::bake(chunk x, z)` and uploaded with `Transfer::updateImage`; after a parameter change at most 16 chunks a frame are rebaked; layers of chunks that left a slot are retired for NUM_FRAMES + 1 frames.

## Lifecycle

### `update`

Main thread, after TreeShade and before the pass updates (line 41).

### `construct`

Image, view, sampler; emplaces SoilLayers (src/renderer/terrain/soil_maps.cpp:17).

### `destroy`

Erases SoilLayers, waits idle, destroys view and sampler (line 66).

## Expected behaviour

- A chunk has its soil map from the first frame it is drawable (unless the layers ran out): SoilLayers::layer returns -1 before.
- RenderSettings::soil false makes every SoilLayers::layer() return -1 (no patches drawn).
- Changing soil_params rebakes at most 16 maps per frame; chunks keep their old map meanwhile.

## Ordering

Before `pass:terrain` and `pass:grass` record (they read SoilLayers). Needs TerrainBuffers from the `Terrain` system.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`ChunkGPU`](../components/ChunkGPU.md) | **R** (read) | view | slot of the chunk (through ChunkLayers::update) |
| [`ChunkReady`](../components/ChunkReady.md) | **R** (read) | view | filter: drawable chunks get a map |
| [`ChunkC`](../components/ChunkC.md) | **R** (read) | get | chunk coordinates for the bake |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`SoilLayers`](../components/SoilLayers.md) | **RW** (readwrite) | emplace, get, erase | chunk->layer table and the enabled flag |
| [`RenderSettings`](../components/RenderSettings.md) | **R** (read) | find | soil, soil_params |
| [`TerrainBuffers`](../components/TerrainBuffers.md) | **R** (read) | find | number of slots |

## Side effects

- GPU uploads of one 67² layer per baked chunk

## Tests

- SOIL.* tests/unit/soil.cpp

## See also

- [docs/ground.md](../../../docs/ground.md)

