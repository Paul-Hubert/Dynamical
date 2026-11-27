# pass.terrain

| | |
|---|---|
| Class | `dy::TerrainPass` (`src/renderer/passes/terrain_pass.h`, `src/renderer/passes/terrain_pass.cpp`) |
| Registered | not a system: created by the `Renderer` when the scene's `renderer.passes` lists `"terrain"`; pass name `Terrain` — scope Pass |
| Params | none (reads `RenderSettings`, `Settings`) |
| Runs | `record()` only (no `update`), on both targets in parallel, after `Sky`, before `Grass` in the usual pass order |

## Purpose

Draws the marching cubes chunks: earth (dark under the grass), patches of mud, stones and sand where the chunk's soil
map says so, rock on the steep faces laid on the two vertical planes, stones at the foot of the rock. Layers are not
faded: the one whose texture stands higher shows; the mud, stones and sand have a relief looked up in baked rays
(docs/ground.md, docs/ground-relief.md).

## Behaviour

**Constructor**
1. Descriptor set 1 (five combined image samplers, fragment): 0 the old `grass.png` / `rock.jpg` array, 1 ground
   albedo array, 2 ground detail array (normal + height + occlusion), 3 relief oblique rays, 4 relief top rays.
2. `loadTextureArray` of `./resources/textures/grass.png` and `rock.jpg`.
3. `loadGround()`: reads `ground.json` from `libraryResourceFile("ground")` (`resources/ground/`, written by
   `tools/ground_import.py`); for each of `mud, stones, sand, rock, earth` takes `tile` (tiles per metre = 1 / tile),
   `smoothness`, `color` and `detail` files. The ten images are decoded with mips (`decodeTextureMips`) on the
   `tf::Executor` context variable (a local executor if none), then uploaded as 2D arrays (sRGB albedo, UNORM detail).
   Any failure logs `Ground textures : ... The soil is drawn in flat colours` and uploads 1x1 flat mean colours.
4. `loadRelief(details)`: with the textures, for mud, stones and sand takes the height channel (B) of the detail
   texture and loads `./resources/ground_relief_<name>.bin` (`loadGrassRaycast`) if its key equals
   `groundReliefKey(heights, w, h, GroundReliefParams{})`; otherwise bakes it (`bakeGroundRelief`, logs the time) and
   writes it (warning if it cannot). The heights of the oblique and top rays are merged level by level into two R8 /
   BC4 (where linearly filterable) 2D arrays. Without the textures, one flat texel each, `reliefBaked = false`.
5. Ground sampler: trilinear, repeat, anisotropy `RenderSettings::textures.ground_anisotropy` (8 without settings)
   clamped to the device limit, where the device has sampler anisotropy.
6. Pipeline layout: set 0 view set, set 1 material set, push constants `TerrainPC` (fragment).

**createPipeline**: `terrain.vert.glsl.spv` + `sceneFragmentShader("terrain")`, terrain vertex input (position,
octahedral normal, curve; `terrainVertexBindings/Attributes`, shared with the grass pass), specialization constants
0-3 azimuths per elevation of the relief rays, 4-5 `low_from`, `low_to`.

**record** (const registry)
1. Returns when there is no `TerrainBuffers` or `RenderSettings::terrain` is false.
2. Push constants once: tiles and smoothness of the five layers, `under_grass` = `grass_params.height` when `grass`
   and `grass_pass` are both true (the terrain is darkened and its depth pushed back under the grass), `library`,
   `scree`, relief depths (0.05, 0.12, 0.04 m) times `RenderSettings::relief * Settings::ground_relief` (0 when not baked).
3. For every `ChunkC + ChunkGPU + ChunkReady`: pushes `chunk` = (origin x, origin z, soil layer from
   `SoilLayers::layer(slot, entity)` or -1, 1 / cube_size), binds the slot's vertex buffer and draws the slot's indirect
   command.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `RenderSettings` | context | R | find (constructor and record) |
| `Executor` | context | R | find (`tf::Executor`, constructor) |
| `Settings` | context | R | find (`ground_relief`) |
| `TerrainBuffers` | context | R | find |
| `SoilLayers` | context | R | find |
| `ChunkC` | component | R | const view |
| `ChunkGPU` | component | R | const view |
| `ChunkReady` | tag | R | const view |

## Side effects

- Files read: `resources/textures/grass.png`, `rock.jpg`, `resources/ground/ground.json` and its textures,
  `resources/ground_relief_{mud,stones,sand}.bin`; written: the relief files when baked.
- Taskflow tasks for decoding in the constructor; CPU bake of the relief (seconds) when the files are stale.
- GPU uploads through the transfer queue; one `drawIndirect` per ready chunk per view.
- Logs: warning without ground textures, info for each relief baked, warning when a relief file cannot be written.

## Interactions

- Needs `Terrain` (meshes, `TerrainBuffers`) and `renderer.soil_maps` (`SoilLayers`, binding 2).
- `pass.grass` sets `RenderSettings::grass_pass` in its constructor: the terrain then darkens under the grass.
- The shader reads the tree shade (binding 1), the lights (3) and with ray tracing the probes.

## Tests and scenes

`SOIL.*` (`tests/unit/soil.cpp`), `RELIEF.*` (`tests/unit/ground_relief.cpp`) cover the CPU parts it relies on;
captures `base`, `grass`, `lighting*`.
