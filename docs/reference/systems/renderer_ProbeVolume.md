---
title: "renderer:ProbeVolume"
kind: renderer
generated: tools/gen_reference.py
class: "ProbeVolume"
scope: ""
---
# renderer:ProbeVolume

With ray tracing only: a brick of 65³ irradiance probes per lit chunk (pages of 8 bricks, 8 pages), traced in the compute commands within a ray budget a frame; the ambient light of every scene shader.

| | |
|---|---|
| Kind | renderer |
| Class | `ProbeVolume` |
| Needs renderer | yes |
| Sources | [`src/renderer/lighting/probe_volume.h:31`](../../../src/renderer/lighting/probe_volume.h#L31), [`src/renderer/lighting/probe_volume.cpp:226`](../../../src/renderer/lighting/probe_volume.cpp#L226), [`src/renderer/lighting/probe_volume.cpp:325`](../../../src/renderer/lighting/probe_volume.cpp#L325) |

## Functionality

**Construction**: an empty 16³ R16 brick index (binding 7), samplers, page/work descriptor layouts, the `probe_update.rt.comp.glsl` pipeline, and per frame in flight a view set (its own `ViewUBO`) and a work list buffer (2^18 probes). Publishes `ctx.probe_index_view`, `probe_light`, `probe_direct` for `writeViewSet` (bindings 8, 9).

**syncBricks(viewer)** (src/renderer/lighting/probe_volume.cpp:226): releases bricks whose chunk is no longer valid, `ChunkLit` + `ChunkVolume`, or is `ChunkDestroying`. Of the chunks with `ChunkC`, `ChunkVolume`, `ChunkLit` (not destroying) without a brick, the nearest to the viewer gets one (evicting the furthest brick when full and clearly further); its probes are classified (`classifyProbes` of logic/lighting/probes.h from `ChunkVolume::values` and the bounds of the `Transform` + `Plant` entities taller than 1.5 m around the chunk, species sizes from `VegetationLibrary`) and the class texture uploaded; the index is re-uploaded on change. Writes `LightingStats::bricks` and `probes_pending`.

**update(time)** (line 325, after `RayScene::update`): the viewer is the `Camera`, replaced by the head when the headset session runs (`VRInput`, `VRRig`). Writes its view UBO (identity matrices, viewer position, `treeShadeView`). Budget = `RenderSettings::probe_rays_per_frame` (default 250000, clamped 0..4M) / `rays_per_probe` (8..256, default 64). `LightingStats::probes_active` and pending. Dispatches into the frame's compute buffer (GPU zone `Probes`): First mode for new bricks; probes within a `Transform` + `PointLight` radius are traced every frame (and 30 frames after); never-swept bricks nearest first; the others by a schedule that favours near bricks (a quarter of their probes a turn); one brick's open air a frame. Trace + Gather blend rays into the stored L1 light (keep 0.85, 0.7 near torches); Fill averages ground probes next to the air.

## Lifecycle

### `update`

Main thread, after RayScene::update: syncBricks, then compute dispatches within the ray budget (src/renderer/lighting/probe_volume.cpp:325).

### `construct`

Index image, pipeline, per-frame view and work sets; publishes the probe bindings in Context.

### `destroy`

Waits idle, clears the Context bindings, destroys views and pipeline.

## Expected behaviour

- Only chunks in the rays (ChunkLit) with a density volume get a brick; at most 64 bricks.
- At most one new brick per frame.
- probe_rays_per_frame = 0 traces nothing (probes keep their first look).
- LightingStats::probes_pending reaches 0 once every brick was swept once and no chunk is waiting for a brick.

## Ordering

After RayScene::update (traces this frame's top level), before PlantVolumes::update, which binds `viewSet()`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`ChunkC`](../components/ChunkC.md) | **R** (read) | view, get | chunk position and centre |
| [`ChunkVolume`](../components/ChunkVolume.md) | **R** (read) | view, get, all_of | density samples for classifyProbes |
| [`ChunkLit`](../components/ChunkLit.md) | **R** (read) | view, all_of | only chunks in the rays get probes |
| [`ChunkDestroying`](../components/ChunkDestroying.md) | **R** (read) | view, all_of | exclude / release |
| [`Plant`](../components/Plant.md) | **R** (read) | view | plants around the chunk: their air is traced |
| [`Transform`](../components/Transform.md) | **R** (read) | view | plant and point light positions |
| [`PointLight`](../components/PointLight.md) | **R** (read) | view | probes within the radius are traced every frame |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`LightingStats`](../components/LightingStats.md) | **W** (write) | get | bricks, probes_pending, probes_active |
| [`RenderSettings`](../components/RenderSettings.md) | **R** (read) | find | rays_per_probe, probe_rays_per_frame, tree_shade (treeShadeView) |
| [`VegetationLibrary`](../components/VegetationLibrary.md) | **R** (read) | find | species height/radius for the plant bounds |
| [`Camera`](../components/Camera.md) | **R** (read) | find | viewer |
| [`VRInput`](../components/VRInput.md) | **R** (read) | find | headset viewer when the session runs |
| [`VRRig`](../components/VRRig.md) | **R** (read) | find | headset placement |

## Side effects

- Compute dispatches with ray queries every frame
- GPU uploads of brick classes and the index
- GPU memory for up to 8 pages of probe textures
- Logs the number of probe pages (and MB) each time a page is created

## Tests

- LIGHT.* tests/unit/lighting.cpp
- captures tests/capture/lighting*.capture.json

## See also

- [docs/lighting.md](../../lighting.md)
- [docs/lighting/built.md](../../lighting/built.md)

