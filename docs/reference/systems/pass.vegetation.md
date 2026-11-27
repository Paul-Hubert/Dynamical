# pass.vegetation

| | |
|---|---|
| Class | `dy::VegetationPass` (`src/renderer/passes/vegetation_pass.h`, `src/renderer/passes/vegetation_pass.cpp`) |
| Registered | not a system: created by the `Renderer` when the scene's `renderer.passes` lists `"vegetation"`; pass name `Vegetation` — scope Pass |
| Params | none (reads `RenderSettings::vegetation_params`) |
| Runs | `update()` on the main thread in `Renderer::render()`, before `PlantVolumes::prepare` and `RayScene::update`; `record()` on both targets in parallel |

## Purpose

Draws every entity with a `Transform` and a `Plant`: the SpeedTree 8 species of the vegetation library
(`resources/vegetation/`), one level of detail per plant and target, alpha tested two-sided leaves, billboard cards in
the distance. With ray tracing it gives each species' most detailed level to the rays (`RayMeshes`, `RayPlantMeshes`)
and draws far plants from the baked volume of their species instead of their billboard.

## Behaviour

**Constructor**: creates the `Plant` and `Transform` storages, emplaces `VegetationStats`, and with ray tracing
(`RayMeshes` present) emplaces `RayPlantMeshes`. Samplers with anisotropy `textures.vegetation_anisotropy` (8 without
settings); a separate atlas sampler whose mips stop at 1/32 of the size. Default 1x1 textures (white, flat normal,
default extra, black).

**request(species)** (at most `max_jobs` = 6 in flight): a `Job` is queued and `tf::Executor::silent_async` runs, on a
copy of the `VegetationLibrary`, `loadSpecies`, `loadGeometry` and `decodeTextureMips` of every map path not loaded yet
(colour and subsurface sRGB, colour alpha-tested with the species cutoff). Nothing Vulkan on the worker.

**finishJob** (main thread, from `update`): on error logs `Vegetation : cannot load <id>` and marks the species
Failed. Otherwise uploads textures (sharing them by path; failed ones log a warning and use defaults), vertex and index
buffers (with ray input usage), one material descriptor set per material. With `RayMeshes`, if level 0 is not a
billboard: a `RayMesh` of kind Plant with one part per draw (mean colour times tint; cut-out leaves get their texture
registered with `RayMeshes::texture`, the alpha cutoff and a transmission colour scaled by `leaf_translucency` 0.45);
writes `RayPlantMeshes::mesh/min/max` of the species. Logs the species loaded.

**update** (main thread)
1. Clears both targets' instance lists; finishes completed jobs.
2. Resets `VegetationStats`; requests the species of `VegetationPreload` (counted as loading when the queue is full);
   counts loaded and loading species.
3. Returns when `RenderSettings::vegetation` is false. `lod_bias` (2), `force_lod` (-1).
4. Eyes: desktop from `Camera` (position, `tan(fov/2)`, forward, a cull cone around the corners of a 21:9 window,
   culling when `vegetation_params.cull`); headset from `VRRig::transform() * VRInput::head.position` when
   `VRInput::session_running` (no culling, tan half fov 1.2).
5. For every `Transform + Plant`: requests unloaded species; skips not ready ones; per active eye: cone culling on the
   bounding sphere; level of detail from `Plant::lod` (fixed, or `Plant::volume` for the last level / the volume),
   `force_lod`, else the first level whose `screen_height` the plant reaches (`height / (2 d tan) * lod_bias`); a
   billboard level with `far_plants_on_screen` and a baked `PlantVolumeSet` entry goes to the volume list instead.
6. Sorts instances by species and level; counts desktop drawn plants and triangles.

**record** (const registry): binds the view set, draws each instance's level draw by draw with the one-sided or
two-sided pipeline of its material (push constants: model matrix, tint with height, alpha cutoff, billboard, normal map
and subsurface switches from `vegetation_params`); then, with `PlantVolumeSet`, one box per far plant with the volume
pipeline (`low` with the texture index, `size` with the voxel).

**Destructor**: spins (`std::this_thread::yield`) until every running job is done.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Plant` | component | R | const view |
| `Transform` | component | R | const view |
| `VegetationLibrary` | context | R | get (copied for workers) |
| `Executor` | context | R | get (`silent_async`) |
| `VegetationStats` | context | W | emplace, reset each update |
| `VegetationPreload` | context | R | find |
| `RenderSettings` | context | R | find |
| `Camera` | context | R | find |
| `VRInput` | context | R | find |
| `VRRig` | context | R | find |
| `RayMeshes` | context | RW | find, `add`, `texture` |
| `RayPlantMeshes` | context | RW | emplace, get |
| `PlantVolumeSet` | context | R | find |

## Side effects

- Worker tasks on the taskflow executor reading `resources/vegetation/` files.
- GPU uploads through the transfer queue; draws per view.
- Logs: info per species, errors and warnings for files that fail.

## Interactions

- `renderer.ray_scene` builds structures for the meshes added here and places plants by `RayPlantMeshes`;
  `renderer.plant_volumes` bakes volumes for species with a mesh and fills `PlantVolumeSet` read here.
- Captures wait for `VegetationStats::species_loading == 0`.
- `ForestSys`, `VegetationScatter`, `VegetationLineup` create the `Plant` entities.

## Tests and scenes

`VEG.*` (`tests/unit/vegetation.cpp`, library and decoding), `FOREST.*`; captures `lighting.capture.json`,
`lighting_volumes.capture.json`.
