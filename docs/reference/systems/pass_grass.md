---
title: "pass:grass"
kind: pass
generated: tools/gen_reference.py
class: "GrassPass"
scope: ""
---
# pass:grass

Grass without blade geometry: redraws every chunk mesh as a shell at the top of the plants and looks each view ray up in rays baked against tiles of ten plant kinds (grass.frag.glsl).

| | |
|---|---|
| Kind | pass |
| Class | `GrassPass` |
| Needs renderer | yes |
| Sources | [`src/renderer/passes/grass_pass.h:22`](../../../src/renderer/passes/grass_pass.h#L22), [`src/renderer/passes/grass_pass.cpp:110`](../../../src/renderer/passes/grass_pass.cpp#L110), [`src/renderer/passes/grass_pass.cpp:393`](../../../src/renderer/passes/grass_pass.cpp#L393), [`src/renderer/passes/grass_pass.cpp:424`](../../../src/renderer/passes/grass_pass.cpp#L424) |

## Functionality

Listed as `"grass"` in `renderer.passes`. The constructor sets `RenderSettings::grass_pass = true` (src/renderer/passes/grass_pass.cpp:112) so that `TerrainPass` darkens the ground under the grass and pushes its depth back.

**Baked rays.** For each of the ten `GrassKind`s, `loadOrBake` (line 68) loads `./resources/grass_raycast_<kind>.bin` when its `key` equals `grassBakeKey(params)`, otherwise runs `bakeGrass` (logic/grass/grass_bake.cpp, all cores) and saves the file. Each `GrassRaycast` is split into textures by `makeGrassTextures` / `makeGrassColour` (height, normal, blade id, colour; BC4/BC5/BC1 where the GPU filters them, else R8/RG8/RGBA8 sRGB; up to 7 mips). The kinds are merged level by level into eight 2D array images (oblique: one layer per azimuth of each elevation of each kind, 204 a kind; top: one layer a kind) bound at set 1 bindings 0,1,4,5,6,7,8,9 with a trilinear sampler whose anisotropy is `RenderSettings::textures.grass_anisotropy` (default 16). The ray layout (azimuths per elevation, `low_from`/`low_to`) and, per kind, tile size, modelled height (`generateGrassTile`), abundance and the `small` mask go to the fragment shader as specialization constants 0..37. `Settings::grass_kind` (command line `grass_kind=clover`) forces one kind everywhere (`forced_kind`, constant 37); an unknown name logs a warning.

**Other textures.** The species noise (`bakeSpeciesNoise`, 256² RGBA8 snorm, binding 10), a tileable 512² noise from `TiledNoise` (binding 2), and the height maps: one R8 layer of a 2D array per chunk slot (65², blank 255, binding 3, read by the vertex shader), with `ChunkLayers heightLayers` mapping chunks to layers.

**update()** (line 393, main thread): needs `RenderSettings` and `TerrainBuffers`. Builds `GrassTopParams` from `grass_params.species`, `patch_amount`, `height_map`, the forced kind and the modelled heights, makes a new `GrassTopField` when `grassTopKey` changes, then `heightLayers.update(reg, slots, key, 16, bake)`: every chunk with `ChunkGPU` + `ChunkReady` that has no layer gets one (bake = `GrassTopField::bake` of its `ChunkC::pos`, uploaded with `Transfer::updateImage`); after a parameter change at most 16 chunks a frame are rebaked; layers of chunks that are gone or replaced are retired for `NUM_FRAMES + 1` frames before reuse.

**record()** (line 424): returns unless `TerrainBuffers`, `RenderSettings::grass` and a top field exist. Fills `GrassPC` from `RenderSettings::grass_params` (base normal, follow_terrain, tile size, height, patch size, `topField->top()`, noise, wind, top_start, layers count with `species.overlap` in thousandths in the high bits, layer spread/patch, patch_amount, colour variation, dryness, curve, shadow, canopy, azimuth_dither, baked_colour, species.size, species.shade). For each chunk with `ChunkC`, `ChunkGPU`, `ChunkReady` that has a height layer it pushes origin, height layer and soil layer (`SoilLayers`), binds the slot's vertex buffer and draws indirect. With a stencil in the scene depth format (`Context::sceneStencil`) and `silhouette > 0` the shell is drawn three times: back faces mark the stencil (`grass_back.frag.glsl`, no colour), front faces whole where the stencil is 0, then front faces with `silhouette` (seen through on crests) where it is 1 (docs/grass/13-see-through.md).

## Lifecycle

### `update`

Main thread, may write: rebuilds the GrassTopField on a key change and bakes/uploads the per-chunk height maps through ChunkLayers (line 393).

### `record`

Reads RenderSettings, TerrainBuffers, SoilLayers and chunk components; draws the shell of every ready chunk with a height layer, up to three times (line 424). Runs concurrently on two taskflow workers, once for the desktop target and once for the headset target (`Renderer::render`, src/renderer/renderer.cpp:229), inside the active render pass with viewport and scissor set; it only reads shared state through a `const entt::registry&`.

### `construct`

Sets RenderSettings::grass_pass; loads or bakes and saves the ten grass ray files; builds and uploads the ray, noise, species and height-map textures; reads Settings::grass_kind and RenderSettings::textures (src/renderer/passes/grass_pass.cpp:110).

### `createPipeline`

Per target: front pipeline (and with a stencil a `cuts` pipeline with stencil reference 1 and a `backs` pipeline with `grass_back.frag.glsl`, front culling, no colour/depth write, stencil replace) (line 338).

### `destroy`

Destroys pipelines, views, samplers, layout and pool.

## Expected behaviour

- RenderSettings::grass_pass is true whenever this pass exists.
- No grass is drawn on a chunk until its height map has a layer (first frame after it gets ChunkGPU + ChunkReady, unless the layers ran out).
- Changing grass_params.species, patch_amount or height_map rebakes at most 16 chunk maps a frame; chunks keep their old map until then.
- The grass ray .bin files are rebaked only when the bake parameters or the baker change (key mismatch).
- RenderSettings::grass false draws nothing.

## Ordering

After `pass:terrain` in the scene lists (drawn over the terrain, reads its depth). `update()` runs after `SoilMaps::update` and before recording, in `Renderer::render`. Needs `TerrainBuffers` from the `Terrain` system. Scenes: player_vr, base, forest_herds, vegetation_test, tautavel_walk_torch, forest, vr_roller, forest_herds_watch, player_horse, forest_walk, forest_torch, player_fps, tautavel_walk.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`ChunkC`](../components/ChunkC.md) | **R** (read) | view, get | chunk coordinates for the height-map bake (update) and origin per draw (record) |
| [`ChunkGPU`](../components/ChunkGPU.md) | **R** (read) | view | mesh slot of a chunk: layer lookup, vertex buffer, indirect command |
| [`ChunkReady`](../components/ChunkReady.md) | **R** (read) | view | filter: drawable meshes only (also what ChunkLayers bakes for) |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`RenderSettings`](../components/RenderSettings.md) | **RW** (readwrite) | get, find | constructor sets grass_pass = true and reads textures.grass_anisotropy; update reads grass_params.species/patch_amount/height_map; record reads grass and all grass_params |
| [`Settings`](../components/Settings.md) | **R** (read) | find | grass_kind (one kind everywhere) |
| [`TerrainBuffers`](../components/TerrainBuffers.md) | **R** (read) | find | slot count (update), vertex buffers and indirect buffer (record) |
| [`SoilLayers`](../components/SoilLayers.md) | **R** (read) | find | soil map layer of each chunk, pushed per draw |

## Side effects

- Reads or writes ./resources/grass_raycast_<kind>.bin for the ten kinds (bakes on all cores when stale; logs times and the megabytes of the textures)
- GPU uploads: ~252 MB of ray textures at construction, one height-map layer per new chunk
- Logs an error when the ray layers exceed maxImageArrayLayers, a warning for an unknown grass_kind or an unwritable file
- Records one to three `drawIndirect` per chunk with a height layer into each target's command buffer

## Tests

- GRASS.* tests/unit/grass.cpp
- GRASS.11-15 tests/unit/grass_textures.cpp

## See also

- [docs/grass.md](../../grass.md)
- [docs/grass/plan.md](../../grass/plan.md)
- [docs/grass/11-height-map.md](../../grass/11-height-map.md)
- [docs/grass/12-elevations.md](../../grass/12-elevations.md)
- [docs/grass/13-see-through.md](../../grass/13-see-through.md)
- [docs/grass/14-colour-map.md](../../grass/14-colour-map.md)
- [docs/grass/15-species.md](../../grass/15-species.md)

