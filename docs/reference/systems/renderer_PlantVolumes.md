---
title: "renderer:PlantVolumes"
kind: renderer
generated: tools/gen_reference.py
class: "PlantVolumes"
scope: ""
---
# renderer:PlantVolumes

With ray tracing only: bakes, a few slices a frame, three 3D textures (density, colour, normal + sky) per plant species against its own acceleration structure; far plants are then boxes in the rays and drawn from the volume.

| | |
|---|---|
| Kind | renderer |
| Class | `PlantVolumes` |
| Needs renderer | yes |
| Sources | [`src/renderer/lighting/plant_volumes.h:32`](../../../src/renderer/lighting/plant_volumes.h#L32), [`src/renderer/lighting/plant_volumes.cpp:38`](../../../src/renderer/lighting/plant_volumes.cpp#L38), [`src/renderer/lighting/plant_volumes.cpp:140`](../../../src/renderer/lighting/plant_volumes.cpp#L140), [`src/renderer/lighting/plant_volumes.cpp:167`](../../../src/renderer/lighting/plant_volumes.cpp#L167), [`src/renderer/lighting/plant_volumes.cpp:202`](../../../src/renderer/lighting/plant_volumes.cpp#L202) |

## Functionality

**Construction** (src/renderer/lighting/plant_volumes.cpp:38): emplaces `PlantVolumeSet`, builds the `plant_bake.rt.comp.glsl` pipeline and a mip sampler, publishes `ctx.plant_volumes` (bindings 10-12).

**prepare()** (line 140, before `RayScene::update`): with `RayPlantMeshes`, finds the next species that has a ray mesh and no volume; `start` (line 70) gives it textures (texel size so that the volume fits 64x128x64, at least 3 cm; species under 2 m tall or past 128 volumes get none) and a fill colour from the mean leaf colour of its `RayMeshes` parts. Sets `RayBake::mesh` (the species mesh) and `origin` so that RayScene places it alone, far under the world.

**update(view_set)** (line 167, after `ProbeVolume::update`): adds the number of species still to bake to `LightingStats::structures_pending`; when the bake mesh was `placed` this frame, dispatches `RenderSettings::streaming.plant_volume_slices` slices (GPU zone `Bake plant volume`). When all slices are done, `finish` (line 202) blits the mips, appends the views to the binding arrays, adds a `RayBox` to `RayMeshes` and stores its index in `RayPlantMeshes::box[species]`, writes `PlantVolumeSet::species[species]`, and logs the size.

## Lifecycle

### `update`

Main thread, after ProbeVolume::update: bake dispatches and finish (line 167).

### `construct`

Emplaces PlantVolumeSet, pipeline, sampler (src/renderer/lighting/plant_volumes.cpp:38).

### `prepare`

Main thread, before RayScene::update: picks the species to bake, writes RayBake (line 140).

### `destroy`

Waits idle, clears ctx.plant_volumes, erases PlantVolumeSet (line 242).

## Expected behaviour

- One species is baked at a time, in library order of the species that loaded with a ray mesh.
- Species under 2 m get no volume (billboards far away, no box in the rays).
- While species are waiting LightingStats::structures_pending > 0, so captures wait for every volume.
- A volume is never rebaked during a run and not kept on disk.

## Ordering

prepare before RayScene::update (RayBake), update after ProbeVolume::update (uses its view set). Needs RayPlantMeshes filled by `pass:vegetation`.

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`PlantVolumeSet`](../components/PlantVolumeSet.md) | **W** (write) | emplace, get, erase | species[] index, bounds and voxel of each baked volume |
| [`RayPlantMeshes`](../components/RayPlantMeshes.md) | **RW** (readwrite) | find, get | reads mesh/min/max; writes box[species] |
| [`RayMeshes`](../components/RayMeshes.md) | **RW** (readwrite) | get | reads part colours of the species mesh; add(RayBox) on finish |
| [`RayBake`](../components/RayBake.md) | **RW** (readwrite) | get | writes mesh and origin; reads placed |
| [`LightingStats`](../components/LightingStats.md) | **RW** (readwrite) | get | structures_pending += species still to bake |
| [`RenderSettings`](../components/RenderSettings.md) | **R** (read) | find | streaming.plant_volume_slices |
| [`VegetationLibrary`](../components/VegetationLibrary.md) | **R** (read) | find | species id for the log |

## Side effects

- Compute dispatches and blits in the frame's compute command buffer
- GPU image allocations per species
- Logs each baked volume
- Records the layout transition of the three 3D images of a new volume into the transfer command buffer (`start`)
- Descriptor set allocation and storage image writes per volume

## Tests

- LIGHT.* tests/unit/lighting.cpp
- captures tests/capture/lighting*.capture.json

## See also

- [docs/lighting.md](../../lighting.md)
- [docs/lighting/built.md](../../lighting/built.md)

