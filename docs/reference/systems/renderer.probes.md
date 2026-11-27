# renderer.probes

| | |
|---|---|
| Class | `dy::ProbeVolume` (`src/renderer/lighting/probe_volume.h`, `src/renderer/lighting/probe_volume.cpp`; CPU model in `logic/lighting/probes.*`) |
| Registered | not a system: owned by `Renderer`, only with ray tracing — scope Pass |
| Params | `RenderSettings::rays_per_probe` (48, clamped 8..256), `probe_rays_per_frame` (250000, clamped 0..4e6; `probe_rays=` on the command line) |
| Runs | `update(time)` in `Renderer::render()` after `RayScene::update`, before `PlantVolumes::update`; records into the compute command buffer of the frame |

## Purpose

The irradiance probes (docs/lighting.md, "Probes"): a brick of 65³ probes per chunk with a surface, one every 4 m, in
pages of 8 bricks (at most 8 pages). Each probe holds the light arriving from all around as two bands of spherical
harmonics per colour (three RGBA16F 3D textures) and how much of the sun and of the sky it sees (RGBA8). Scene shaders
read them (`probeLight()` of `include/probes.glsl`): the ambient light, and the sun's shadow beyond the traced range.

## Behaviour

**Constructor**: empty brick index table (16³ R16, wraps); samplers; descriptor layouts; pipeline
`probe_update.rt.comp.glsl.spv`; per frame slot a view set + view UBO and a work list buffer; publishes
`Context::probe_index_view`, `probe_index_sampler`, `probe_light`, `probe_direct`.

**update**
1. Viewer: `Camera` position, or the headset (`VRRig::transform() * VRInput::head.position`) when the session runs.
2. `syncBricks`: releases bricks whose chunk is no longer valid, `ChunkLit + ChunkVolume`, or is `ChunkDestroying`.
   Of the `ChunkC + ChunkVolume + ChunkLit` chunks without a brick (not destroying) the nearest gets one per frame; when
   full, the furthest brick goes if it is more than a chunk further. New pages are created as needed (log
   `Lighting : N pages of probes, M MB`). The plants within reach of the chunk (`Transform + Plant` with
   `VegetationLibrary` sizes, taller than 1.5 m) and the chunk's densities classify its probes (`classifyProbes`:
   traced in the air near the ground or a plant, filled just under the ground, left alone elsewhere); the classes are
   uploaded into the page. The index table is uploaded when bricks changed. Writes `bricks` and `probes_pending`.
3. Fills the frame's view UBO (identity matrices, viewer position and time, `tree_shade`) and writes its view set.
4. Budget: `probe_rays_per_frame / rays_per_probe` probes; grows the hit buffer. Adds `probes_active` and the probes of
   bricks never swept to `probes_pending`.
5. Records (GPU zone `Probes`), each dispatch followed by a barrier:
   - new bricks: `First` over all probes (today's look: the open sky dimmed by the tree shade);
   - probes within the radius of a `Transform + PointLight` (torch): marked hot for 30 frames, traced and gathered every
     frame keeping 0.7 of what they held;
   - bricks never traced through, nearest first: as many probes as the budget allows (`Trace` then `Gather`, then
     `Fill` a proportional share of the under-ground probes);
   - the others by a schedule: the earliest turn gets max(a quarter of its probes, 256) traced (keep 0.85), its next
     turn comes sooner the nearer it is (weight 1 / (1 + d²) in chunks);
   - one brick a frame gets `Open` (the open-air probes take the sky as it is now).
6. Flushes the work list and a barrier to all commands (the scene shaders of this frame read the probes).

**viewSet()**: the view set written this frame, for `PlantVolumes::update`.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `LightingStats` | context | RW | get |
| `RenderSettings` | context | R | find |
| `Camera` | context | R | find |
| `VRInput` | context | R | find |
| `VRRig` | context | R | find |
| `ChunkC` | component | R | view, get |
| `ChunkVolume` | component | R | view, get, all_of |
| `ChunkLit` | tag | R | view, all_of |
| `ChunkDestroying` | tag | R | exclude, all_of |
| `VegetationLibrary` | context | R | find |
| `Plant` | component | R | const view |
| `Transform` | component | R | const view |
| `PointLight` | component | R | const view |

## Side effects

- GPU: up to 8 pages of about 61 MB; uploads of classes and the index table; compute dispatches each frame. Nothing is
  kept between runs.
- Logs a line per page created.

## Interactions

- After `renderer.ray_scene` (bricks only for chunks in the rays, rays need this frame's structure).
- Captures wait for `LightingStats::settled()` (`probes_pending == 0`).

## Tests and scenes

`LIGHT.5` to `LIGHT.7` (`tests/unit/lighting.cpp`: `ProbeLight`, `classifyProbes`, `ProbeBricks`); captures
`lighting*.capture.json` (`lighting_torch` for the hot probes).
