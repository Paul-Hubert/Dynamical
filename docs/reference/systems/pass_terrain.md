---
title: "pass:terrain"
kind: pass
generated: tools/gen_reference.py
class: "TerrainPass"
scope: ""
---
# pass:terrain

Draws every meshed marching-cubes chunk with its indirect draw: earth, soil patches (mud, stones, sand) with their relief, rock on steep faces (terrain.frag.glsl).

| | |
|---|---|
| Kind | pass |
| Class | `TerrainPass` |
| Needs renderer | yes |
| Sources | [`src/renderer/passes/terrain_pass.h:26`](../../../src/renderer/passes/terrain_pass.h#L26), [`src/renderer/passes/terrain_pass.cpp:69`](../../../src/renderer/passes/terrain_pass.cpp#L69), [`src/renderer/passes/terrain_pass.cpp:320`](../../../src/renderer/passes/terrain_pass.cpp#L320) |

## Functionality

Listed as `"terrain"` in a scene's `renderer.passes`. Construction loads all GPU resources; there is no `update()`: the pass only records.

**Construction** (src/renderer/passes/terrain_pass.cpp:69). A material descriptor set (set 1) with five combined image samplers: binding 0 the legacy two-layer array (`resources/textures/grass.png`, `rock.jpg`), bindings 1 and 2 the ground textures (albedo; normal + height + occlusion) of five layers mud, stones, sand, rock, earth, bindings 3 and 4 the relief rays (oblique and top). `loadGround()` (line 134) reads `libraryResourceFile("ground")/ground.json` (written by tools/ground_import.py), takes each layer's `tile` (tiles per metre = 1/tile) and `smoothness`, and decodes the eight images with mips on the `tf::Executor` context variable (a local executor when there is none). On any failure it logs a warning and uploads 1x1 flat colours (`ground_flat`). `loadRelief()` (line 235) takes the height channel of the mud, stones and sand detail textures and, through `loadOrBakeRelief` (line 213), loads `./resources/ground_relief_<name>.bin` when its key matches `groundReliefKey`, otherwise bakes it with `bakeGroundRelief` (logic/terrain/ground_relief.h, the grass ray baker on a tile of triangles) and writes the file. The heights are uploaded as one 2D array per kind of ray (BC4 where the GPU filters it, R8 otherwise). The ground sampler is trilinear, anisotropic by `RenderSettings::textures.ground_anisotropy` (default 8, clamped to the device limit).

**Pipeline** (line 294): `terrain.vert.glsl` + `sceneFragmentShader("terrain")`, the `TerrainVertex` input (32 bytes: position, octahedral normal, curve), specialization constants 0..5 for the relief ray layout (azimuths per elevation, `low_from`, `low_to`).

**Record** (line 320): reads `RenderSettings`, `TerrainBuffers` and `SoilLayers` from the context; returns when there are no buffers or `RenderSettings::terrain` is false. Pushes the `TerrainPC` constants once: ground tiles and smoothness per layer, `under_grass` = `grass_params.height` when both `grass` and `grass_pass` are on (the ground under the grass is darkened and its depth pushed back), `library` (textures found), `scree`, and the relief depth of each soil kind (0.05, 0.12, 0.04 m) times `RenderSettings::relief` times `Settings::ground_relief` (0 when the relief was not baked). Then for every entity with `ChunkC`, `ChunkGPU` and `ChunkReady` it pushes the chunk origin on the ground and its soil map layer (`SoilLayers::layer(slot, entity)`, -1 for none), binds the slot's vertex buffer `TerrainBuffers::vertices[slot]` and issues one `drawIndirect` at `slot * indirect_stride` (the vertex count was written by the marching cubes shader, the mesh never returns to the CPU).

## Lifecycle

### `update`

Not overridden.

### `record`

Reads RenderSettings, Settings, TerrainBuffers, SoilLayers; one indirect draw per ready chunk (src/renderer/passes/terrain_pass.cpp:320). Runs concurrently on two taskflow workers, once for the desktop target and once for the headset target (`Renderer::render`, src/renderer/renderer.cpp:229), inside the active render pass with viewport and scissor set; it only reads shared state through a `const entt::registry&`.

### `construct`

Descriptor pool/layout/set, legacy textures, `loadGround()` (taskflow decode of ground textures, fallback to flat colours), `loadRelief()` (load or bake and save `resources/ground_relief_<kind>.bin`), samplers (anisotropy from `RenderSettings::textures`), pipeline layout with `TerrainPC` push constants.

### `createPipeline`

One pipeline per target with the relief specialization constants (src/renderer/passes/terrain_pass.cpp:294).

### `destroy`

Destroys pipelines, views, samplers, layouts and pool.

## Expected behaviour

- Draws nothing until `TerrainBuffers` exists (the `Terrain` system's init) and nothing when `RenderSettings::terrain` is false.
- A chunk is drawn only once it has both `ChunkGPU` and `ChunkReady` (its marching cubes were recorded in a submitted compute batch).
- A chunk whose soil map is not baked yet (or `RenderSettings::soil` off) is drawn with soil layer -1: earth and rock only.
- Without resources/ground the soil is drawn in flat colours and the relief is flat (a warning is logged).
- The relief bake runs once per change of the ground textures or of the baker; afterwards the .bin is reused.

## Ordering

Drawn after `pass:sky`, before `pass:grass` (draw order is the scene's list). Needs `TerrainBuffers` (Terrain system, renderer/terrain/terrain_sys.cpp) and `SoilLayers` (SoilMaps, updated at the start of `Renderer::render` before the passes record). Scenes: player_vr, base, wheel_view, forest_herds, vegetation_test, tautavel_walk_torch, forest, vr_roller, sphere_view_heuristic, forest_herds_watch, ik_walk_terrain, animals_test, player_horse, forest_walk, forest_torch, animals_gait, sphere_view, walker_demo_terrain_view, player_fps, tautavel_walk, walker_terrain_view.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`ChunkC`](../components/ChunkC.md) | **R** (read) | view, get | chunk position: origin on the ground pushed per draw |
| [`ChunkGPU`](../components/ChunkGPU.md) | **R** (read) | view | the chunk's mesh slot: vertex buffer and indirect command index |
| [`ChunkReady`](../components/ChunkReady.md) | **R** (read) | view | filter: only meshes computed in a submitted compute batch are drawn |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`RenderSettings`](../components/RenderSettings.md) | **R** (read) | find | terrain on/off, grass + grass_pass + grass_params.height (under_grass), scree, relief, textures.ground_anisotropy (constructor) |
| [`Settings`](../components/Settings.md) | **R** (read) | find | ground_relief scale of the relief depth (command line ground_relief=0 flattens it) |
| [`TerrainBuffers`](../components/TerrainBuffers.md) | **R** (read) | find | indirect buffer, stride and per-slot vertex buffers |
| [`SoilLayers`](../components/SoilLayers.md) | **R** (read) | find | layer of each chunk's soil map (layer(slot, entity)) |
| [`Executor`](../components/Executor.md) | **R** (read) | find | constructor: decodes the ground textures on its workers |

## Side effects

- Reads resources/textures/grass.png and rock.jpg (legacy array, binding 0)
- Reads resources/ground/ground.json and its textures (via libraryResourceFile)
- Reads or writes ./resources/ground_relief_<mud|stones|sand>.bin (bakes the relief when stale, CPU heavy, logs the time)
- Taskflow jobs (texture decode) during construction
- GPU uploads of textures through Transfer
- Logs a warning when the ground textures are missing or a relief file cannot be written
- Descriptor writes of the material set (bindings 0-4) at construction
- Tracy zone `Decode ground texture` per decoded image
- Records one `drawIndirect` per ready chunk into each target's command buffer

## Tests

- SOIL.* tests/unit/soil.cpp
- RELIEF.* tests/unit/ground_relief.cpp
- TERRAIN.* tests/unit/terrain_normals.cpp

## See also

- [docs/ground.md](../../ground.md)
- [docs/ground-relief.md](../../ground-relief.md)

