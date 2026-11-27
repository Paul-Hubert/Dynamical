# renderer.soil_maps

| | |
|---|---|
| Class | `dy::SoilMaps` (`src/renderer/terrain/soil_maps.h`, `src/renderer/terrain/soil_maps.cpp`), with `dy::ChunkLayers` (`src/renderer/terrain/chunk_layers.h`) |
| Registered | not a system: owned by `Renderer`, always there — scope Pass |
| Params | `RenderSettings::soil`, `RenderSettings::soil_params` |
| Runs | `update()` in `Renderer::render()` after `TreeShade::update`, before the passes' updates and the transfer submission |

## Purpose

Puts the patches of mud, stones and sand of the ground (`SoilField`, `logic/terrain/soil.h`) on the GPU: one 67² RGBA8
map per chunk (RGB how far into a patch of each kind, A the height of the grass next to them), in a layer of one 2D
array image bound at set 0 binding 2 of every scene pipeline. Publishes which layer each chunk has in the `SoilLayers`
context variable for the passes that record.

## Behaviour

- Constructor: the array has `min(TerrainSys::max_slots (2048), maxImageArrayLayers)` layers, all zeros (no soil until
  a chunk has its map), created through the transfer queue; writes `Context::soil_view` and a clamp-to-edge linear
  `soil_sampler`; emplaces `SoilLayers { ChunkLayers(layers) }`.
- `update`:
  1. Returns without `RenderSettings` or `TerrainBuffers`.
  2. `SoilLayers::enabled = RenderSettings::soil` (when false `layer()` returns -1: no soil drawn, grass everywhere).
  3. A new `SoilField` when `soilKey(soil_params)` changed.
  4. `ChunkLayers::update(reg, slots, key, 16, bake)`: increments its frame; retired layers older than
     `NUM_FRAMES + 1` frames return to the free list; for every `ChunkGPU + ChunkReady` chunk: a slot that went to
     another entity retires its layer; a chunk without a layer, or (at most 16 a frame) one baked with another key, gets
     a free layer and is baked (`SoilField::bake(ChunkC::pos.xz)` → `Transfer::updateImage` of that layer), its previous
     layer retired; slots not seen this frame (chunk gone) retire theirs. When layers run out a chunk stays without
     (layer -1).
- Destructor: erases `SoilLayers`, waits for the device, destroys the view and sampler.

`ChunkLayers::layer(slot, entity)` is the only member read while the targets record (const).

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `SoilLayers` | context | RW | emplace, get, erase |
| `RenderSettings` | context | R | find |
| `TerrainBuffers` | context | R | find |
| `ChunkGPU` | component | R | view (`ChunkLayers::update`) |
| `ChunkReady` | tag | R | view |
| `ChunkC` | component | R | get |

## Side effects

- CPU bake on the main thread per new chunk; GPU image uploads through the transfer queue.

## Interactions

- After `Terrain` (gives `ChunkGPU`, `ChunkReady`); the map is uploaded in the same frame's transfer submission, before
  the chunk is first drawn.
- Read by `pass.terrain` and `pass.grass` (`SoilLayers::layer`), and by their shaders (binding 2).
- The grass pass uses its own `ChunkLayers` for the grass heights the same way.

## Tests and scenes

`SOIL.*` (`tests/unit/soil.cpp`) covers `SoilField`; scenes with soil: `tautavel_walk`, `forest`.
