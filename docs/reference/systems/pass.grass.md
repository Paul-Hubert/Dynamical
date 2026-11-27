# pass.grass

| | |
|---|---|
| Class | `dy::GrassPass` (`src/renderer/passes/grass_pass.h`, `src/renderer/passes/grass_pass.cpp`) |
| Registered | not a system: created by the `Renderer` when the scene's `renderer.passes` lists `"grass"`; pass name `Grass` — scope Pass |
| Params | none (reads `RenderSettings::grass_params`, `Settings::grass_kind`) |
| Runs | `update()` on the main thread in `Renderer::render()` after `SoilMaps::update`; `record()` on both targets in parallel, after `Terrain` |

## Purpose

Grass without blade geometry (docs/grass.md): the terrain chunks are drawn again as a shell at the top of the grass;
each fragment of `grass.frag.glsl` looks its view ray up in rays baked against a generated tile of plants of ten kinds
(`GrassKind`), up to four layers of species, and writes the closest hit. The pass also owns the per-chunk height maps
of the top of the plants (`GrassTopField`), read by `grass.vert.glsl`.

## Behaviour

**Constructor**
1. Sets `RenderSettings::grass_pass = true` (`ctx().get`: the settings must exist; the terrain pass then darkens the
   ground under the grass).
2. Set 1 with eleven combined image samplers: 0, 1, 4, 5, 6, 7, 8, 9 the baked rays (oblique heights, top heights,
   oblique normals, oblique ids, top normals, top ids, oblique colours, top colours), 2 the tiled noise, 3 the height
   maps (vertex stage), 10 the species noise.
3. Samplers: repeat trilinear for the noises; the ray sampler trilinear with anisotropy
   `RenderSettings::textures.grass_anisotropy` (16 without settings) clamped to the device limit.
4. `Settings::grass_kind` non-empty: `grassKindFromName` gives `forced_kind` (one kind everywhere), else a warning.
5. For each of the ten kinds `loadOrBake(kind)`: `./resources/grass_raycast_<name>.bin` is used when its key equals
   `grassBakeKey(GrassBakeParams{kind})`, else `bakeGrass` runs on the main thread (logged with its time) and the file
   is written (warning if not). The layout (azimuths per elevation, `low_from`, `low_to`) is taken from kind 0;
   `generateGrassTile` gives each kind's tile size and height, `grassKindInfo` its abundance and `small` bit. These
   go to the fragment shader as specialization constants (`RayLayout`).
6. The textures of all kinds are merged level by level and uploaded as 2D arrays (`slices * 10` layers for oblique,
   10 for top) in BC4 / BC5 / BC1 sRGB when the GPU filters all three (`blocksSupported`), else R8 / RG8 / RGBA8 sRGB.
   Logs the total size. Logs an error when the layers exceed `maxImageArrayLayers`.
7. Uploads the species noise (`bakeSpeciesNoise`, RGBA8 snorm) and a tiled noise (`TiledNoise`, 3 channels).
8. Creates the height array: R8, `grass_height::size`² texels, `min(TerrainSys::max_slots, maxImageArrayLayers)`
   layers filled with 255; `heightLayers` (`ChunkLayers`) hands out the layers.

**createPipeline**: shell pipeline (`grass.vert.glsl.spv`, `sceneFragmentShader("grass")`, terrain vertex input).
Where `ctx.sceneStencil()`: also `backs` (front-face culled shell, `grass_back.frag.glsl.spv`, no colour or depth write,
stencil replace with 1) and `cuts` (front faces where the stencil is 1); the front pipeline draws where it is 0.

**update** (main thread)
1. Returns without `RenderSettings` or `TerrainBuffers`.
2. Builds `GrassTopParams` from `grass_params.species`, `patch_amount`, `forced_kind`, `height_map` and the kind
   heights; when its key changed a new `GrassTopField` is made.
3. `heightLayers.update(reg, slots, key, 16, bake)`: every `ChunkGPU + ChunkReady` chunk without a map gets a free layer;
   at most 16 chunks a frame whose map was baked with another key are baked again; slots that changed hands or whose
   chunk is gone release their layer after `NUM_FRAMES + 1` frames. The bake reads `ChunkC::pos`, runs
   `GrassTopField::bake` and uploads the 65² texels with `Transfer::updateImage` into that layer.

**record** (const registry)
1. Returns without `TerrainBuffers`, `RenderSettings`, `grass` or a top field.
2. Pushes `GrassPC` (base normal, follow terrain, tile size, height, patch size, top, noise, wind, layers with the
   species overlap in the high bits, colours, curve, shadow, canopy, silhouette, azimuth dither, baked colour, species
   size and shade).
3. For each `ChunkC + ChunkGPU + ChunkReady` with a height layer (skipped otherwise): pushes (origin x, z, height layer,
   soil layer or -1) and draws the slot's indirect command.
4. When `grass_params.silhouette > 0` and the cut pipeline exists: draws all chunks with `backs`, then the front
   pipeline, then `cuts` with the silhouette; else the front pipeline only.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `RenderSettings` | context | RW | get (writes `grass_pass`), find |
| `Settings` | context | R | find (`grass_kind`) |
| `TerrainBuffers` | context | R | find |
| `SoilLayers` | context | R | find (record) |
| `ChunkC` | component | R | view, get |
| `ChunkGPU` | component | R | view |
| `ChunkReady` | tag | R | view |

## Side effects

- Files: reads and, when stale, writes `resources/grass_raycast_<kind>.bin` (ten kinds, never committed).
- CPU: baking the rays can take seconds per kind at start; height maps baked on the main thread.
- GPU: about 252 MB of baked ray textures (uncompressed), uploads via the transfer queue; three draws of every chunk per
  view with see-through on.
- Logs: info per kind baked and the total size, warnings, an error on too many layers.

## Interactions

- Needs `Terrain` (meshes) and `renderer.soil_maps` (`SoilLayers`, binding 2: no grass on the patches).
- Changes `pass.terrain`'s output through `RenderSettings::grass_pass`.
- `GrassTopField` must match `grassSpeciesAt` / `species()` of `grass.frag.glsl`.

## Tests and scenes

`GRASS.*` (`tests/unit/grass.cpp`, `lookupGrass` mirrors the shader), `GRASS.11` to `GRASS.15`
(`tests/unit/grass_textures.cpp`); captures `grass.capture.json`, `grass_times.capture.json`.
