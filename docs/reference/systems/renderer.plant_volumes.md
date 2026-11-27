# renderer.plant_volumes

| | |
|---|---|
| Class | `dy::PlantVolumes` (`src/renderer/lighting/plant_volumes.h`, `src/renderer/lighting/plant_volumes.cpp`) |
| Registered | not a system: owned by `Renderer`, only with ray tracing — scope Pass |
| Params | `RenderSettings::streaming.plant_volume_slices` (8 slices a frame) |
| Runs | `prepare()` in `Renderer::render()` after the passes' updates and before `RayScene::update`; `update(view_set)` after `ProbeVolume::update` |

## Purpose

The baked volumes of the plants (docs/lighting.md, "Plant volumes"): per species three 3D RGBA8 textures over the
bounds of its most detailed level, at most 64 x 128 x 64 texels with up to 4 levels: density (rgb light stopped per
colour, a how likely a ray meets something), colour (rgb mean colour, a how much is leaf), normal (rg octahedral mean
normal, b sky seen through its own plant). Far from the viewers a plant is then a box in the rays (`RayBox`) and, on
screen, `VegetationPass` draws it from the same textures in place of its billboard (`PlantVolumeSet`). Not kept on disk.

## Behaviour

- Constructor: emplaces `PlantVolumeSet`; storage image layout, pool for 128 volumes, pipeline
  `plant_bake.rt.comp.glsl.spv` (set 0 view set, set 1 the three images), linear clamp sampler; publishes
  `Context::plant_volumes`.
- `prepare`: with `RayPlantMeshes`, walks the species that have a ray mesh and no volume yet; when nothing is being
  baked, `start(species)`: species shorter than 2 m (`min_height`) or past 128 volumes get none (marked done);
  otherwise a texel size = max(extent / (64, 128, 64), 3 cm), the image size, levels, a fill colour (mean of the leaf
  parts of its `RayMeshes` mesh), images in GENERAL layout (barrier in the transfer command buffer), the storage set.
  Writes `RayBake::mesh` (the species mesh, or -1) and `origin` (0, -20000, 0): far under the world, seen by the Bake
  mask only.
- `update`: adds the species still to bake to `LightingStats::structures_pending` (captures wait for them). When a bake
  is running and `RayBake::placed` (RayScene put it in this frame's top level structure): records one dispatch over
  up to `plant_volume_slices` z slices (GPU zone `Bake plant volume`), then a barrier. After the last slice `finish`:
  blits the smaller levels, appends the three views to the binding 10-12 lists, adds a `RayBox` to `RayMeshes` and
  stores its index in `RayPlantMeshes::box[species]`, writes `PlantVolumeSet::species[species]`, logs
  `Lighting : volume of <id>, X x Y x Z texels of N cm`.
- Destructor: waits for the device, resets `Context::plant_volumes`, erases `PlantVolumeSet`, destroys views.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `PlantVolumeSet` | context | W | emplace, get, erase |
| `RayPlantMeshes` | context | RW | find, get |
| `RayMeshes` | context | RW | get, `add(RayBox)` |
| `RayBake` | context | RW | get |
| `LightingStats` | context | RW | get |
| `RenderSettings` | context | R | find |
| `VegetationLibrary` | context | R | find (log) |

## Side effects

- GPU: 3D images per species, compute dispatches and blits in the compute command buffer; descriptor lists published
  for the view sets. Logs a line per volume.

## Interactions

- After `pass.vegetation` gave the species meshes; around `renderer.ray_scene` (prepare before it, update after it).
- `pass.vegetation` reads `PlantVolumeSet`; `renderer.ray_scene` places the boxes.

## Tests and scenes

Capture `lighting_volumes.capture.json` (scene `vegetation_test`).
