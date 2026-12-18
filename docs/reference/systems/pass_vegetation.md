---
title: "pass:vegetation"
kind: pass
generated: tools/gen_reference.py
class: "VegetationPass"
scope: ""
---
# pass:vegetation

Draws every Transform + Plant entity with the SpeedTree geometry of its species (loaded on first use on taskflow), one level of detail per plant and target, and with ray tracing far plants from their baked volume.

| | |
|---|---|
| Kind | pass |
| Class | `VegetationPass` |
| Needs renderer | yes |
| Sources | [`src/renderer/passes/vegetation_pass.h:29`](../../../src/renderer/passes/vegetation_pass.h#L29), [`src/renderer/passes/vegetation_pass.cpp:59`](../../../src/renderer/passes/vegetation_pass.cpp#L59), [`src/renderer/passes/vegetation_pass.cpp:334`](../../../src/renderer/passes/vegetation_pass.cpp#L334), [`src/renderer/passes/vegetation_pass.cpp:481`](../../../src/renderer/passes/vegetation_pass.cpp#L481) |

## Functionality

Listed as `"vegetation"` in `renderer.passes`.

**Construction** (src/renderer/passes/vegetation_pass.cpp:59): makes sure the `Plant` and `Transform` storages exist, emplaces `VegetationStats`, loads the library through `vegetationLibrary(reg)` (emplaces `VegetationLibrary` and reads resources/vegetation when absent) and sizes the species table. With ray tracing (`RayMeshes` present, i.e. `RayScene` exists) it emplaces `RayPlantMeshes` with one `-1` mesh per species. Samplers (anisotropy `RenderSettings::textures.vegetation_anisotropy`, default 8; an atlas sampler whose lod stops at 1/32), default textures, material layout (4 maps), and with ray tracing a second layout for the volume boxes.

**Loading** (`request`, line 145): the first time a plant (or `VegetationPreload`) needs species `i`, a `Job` is queued with `tf::Executor::silent_async` (at most 6 at a time) that reads a copy of the `VegetationLibrary`: `loadSpecies`, `loadGeometry`, and decodes every texture not loaded yet with mips. `finishJob` (line 210, main thread, from `update`) uploads textures, vertex/index buffers, builds the material descriptor sets, and with ray tracing hands the most detailed non-billboard level to the rays: a `RayMesh` (kind Plant, parts per draw with mean colour, alpha-tested leaf texture registered with `RayMeshes::texture`, transmission) added to `RayMeshes`, its index stored in `RayPlantMeshes::mesh[species]` with the species bounds in `min`/`max`. Failures log an error; the species is marked Failed.

**update()** (line 334, main thread): finishes done jobs, resets `VegetationStats` and counts loaded/loading species (requests preloads). Returns when `RenderSettings::vegetation` is false. Builds an eye per target: desktop from `Camera` (position, fov, forward, a cone over a 21:9 window for culling when `vegetation_params.cull`), headset from `VRRig` and `VRInput::head` when the session runs (no culling). For each `Transform` + `Plant` it requests unknown species, skips unready ones, culls against the cone, picks the level of detail by projected height times `vegetation_params.lod_bias` (or `force_lod`, or `Plant::lod`; `Plant::volume` always the volume; a plant smaller on screen than the last level's threshold is not drawn), and where the chosen level is a billboard and `far_plants_on_screen` is on and the species' volume is baked (`PlantVolumeSet::species[s].index >= 0`) it lists a volume box instead. Instances are sorted by species and level; desktop instances count into `stats.drawn` and `stats.triangles`.

**record()** (line 481): binds per species vertex/index buffers, per material the one- or two-sided pipeline and material set, pushes model matrix, tint and flags (alpha cutoff, billboard, normal map / subsurface by `vegetation_params`), draws indexed. Then the volume boxes: 36 vertices each with `vegetation_volume.vert/.rt.frag`, reading `PlantVolumeSet` for the volume index, bounds and voxel size.

## Lifecycle

### `update`

Main thread, may write: finishes loading jobs (GPU uploads, RayMeshes/RayPlantMeshes), requests species, writes VegetationStats, picks LODs and builds the per-target instance lists (line 334).

### `record`

Reads its own instance lists, RenderSettings and PlantVolumeSet only (line 481). Runs concurrently on two taskflow workers, once for the desktop target and once for the headset target (`Renderer::render`, src/renderer/renderer.cpp:229), inside the active render pass with viewport and scissor set; it only reads shared state through a `const entt::registry&`.

### `construct`

Storages Plant/Transform, emplaces VegetationStats (and RayPlantMeshes with ray tracing), loads VegetationLibrary, creates samplers/layouts (src/renderer/passes/vegetation_pass.cpp:59).

### `createPipeline`

Per target: one-sided and two-sided `vegetation.vert` + `sceneFragmentShader("vegetation")`; with ray tracing the volume box pipeline (`vegetation_volume.vert.glsl`, `vegetation_volume.rt.frag.glsl`) (line 108).

### `destroy`

Waits for running jobs, destroys pipelines, views, samplers, layouts, pool.

## Expected behaviour

- A species is loaded once, the first frame a Plant of it (or VegetationPreload) asks; until loaded its plants are missing and VegetationStats::species_loading > 0 (captures wait for 0).
- Each plant is drawn at most once per target with one level of detail.
- Desktop plants outside the view cone are not drawn when vegetation_params.cull is on; headset plants are never culled.
- With ray tracing, plants beyond the billboard distance are drawn from their species volume once it is baked (and far_plants_on_screen).
- VegetationStats is rewritten from scratch every frame.

## Ordering

Drawn after terrain and grass in the scene lists. `update()` runs before `RayScene::update`/`PlantVolumes::prepare` in `Renderer::render`, so meshes it adds to `RayMeshes` are built in the same frame's compute commands. Plants come from `Forest`, `VegetationScatter`, `VegetationLineup`. Scenes: forest_herds, vegetation_test, tautavel_walk_torch, forest, forest_herds_watch, player_horse, forest_walk, forest_torch, tautavel_walk.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Plant`](../components/Plant.md) | **R** (read) | view | species index and forced lod (Plant::lod, Plant::volume) |
| [`Transform`](../components/Transform.md) | **R** (read) | view | position, scale.y (height, radius), matrix |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`VegetationLibrary`](../components/VegetationLibrary.md) | **RW** (readwrite) | find, emplace, get | vegetationLibrary(reg) emplaces and loads it when absent; species defs copied to the worker |
| [`VegetationStats`](../components/VegetationStats.md) | **W** (write) | emplace, get | rewritten every update: plants, drawn, triangles, species_loaded, species_loading |
| [`VegetationPreload`](../components/VegetationPreload.md) | **R** (read) | find | species to load ahead of the plants (ForestSys) |
| [`RenderSettings`](../components/RenderSettings.md) | **R** (read) | find | vegetation on/off, vegetation_params (lod_bias, force_lod, cull, normal_maps, subsurface), far_plants_on_screen, textures.vegetation_anisotropy |
| [`Camera`](../components/Camera.md) | **R** (read) | find | desktop eye: position, fov, forward |
| [`VRInput`](../components/VRInput.md) | **R** (read) | find | session_running, head pose |
| [`VRRig`](../components/VRRig.md) | **R** (read) | find | stage to world transform of the head |
| [`RayMeshes`](../components/RayMeshes.md) | **RW** (readwrite) | find | with ray tracing: adds the mesh of each loaded species and registers its leaf textures |
| [`RayPlantMeshes`](../components/RayPlantMeshes.md) | **RW** (readwrite) | emplace, get | emplaced with -1 per species; mesh, min, max of each species written when it loads |
| [`PlantVolumeSet`](../components/PlantVolumeSet.md) | **R** (read) | find | baked volume of each species: chooses the volume box and fills its push constants |
| [`Executor`](../components/Executor.md) | **R** (read) | get | silent_async loading jobs |

## Side effects

- Taskflow jobs reading the species files and textures of resources/vegetation (VegetationLibrary directory)
- GPU uploads of geometry and textures on the main thread
- Logs each loaded species, errors for species/textures that cannot load
- Records indexed draws per instance and material, and 36-vertex volume boxes, into each target's command buffer

## Tests

- VEG.* tests/unit/vegetation.cpp
- FOREST.* tests/unit/forest.cpp

## See also

- [docs/vegetation.md](../../vegetation.md)
- [docs/forest.md](../../forest.md)
- [docs/lighting.md](../../lighting.md)

