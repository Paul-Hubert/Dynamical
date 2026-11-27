# renderer.ray_scene

| | |
|---|---|
| Class | `dy::RayScene` (`src/renderer/lighting/ray_scene.h`, `src/renderer/lighting/ray_scene.cpp`; shared types in `ray_meshes.h`) |
| Registered | not a system: owned by `Renderer`, only where the device has ray queries (`ctx.device.ray.enabled()`; `ray_tracing=false` forces it off) — scope Pass |
| Params | `RenderSettings::streaming.ray_chunks` (8), `lighting[t].plant_geometry_range` (120 m), `far_plants_in_rays` |
| Runs | `update()` in `Renderer::render()` after the passes' updates and `PlantVolumes::prepare`, before `ProbeVolume::update`; records into the compute command buffer of the frame, after `Terrain`'s marching cubes |

## Purpose

What the rays of the lighting see (docs/lighting.md): a bottom level acceleration structure per chunk (from the vertex
buffer the marching cubes shader fills), per mesh the passes give (`RayMeshes`: plant species, models), per animal near
the viewers (`RayAnimals`, refitted), a unit box for far plants, and the top level structure built again every frame so
that the graphics shaders of the frame trace the scene of their own frame. The geometry table (binding 5) tells a shader
what it hit (`RayGeometry` of `include/rays.glsl`).

## Behaviour

**Constructor**: creates the `ChunkLit`, `ChunkTriangles`, `PlantInRays`, `PlantRayTransforms` storages; connects
`on_destroy<ChunkTriangles>` to `onChunkGone`; emplaces `LightingStats`, `RayMeshes`, `RayBake`; adds geometry entry 0
(kind Terrain); creates a top level structure for 4096 instances.

**update** (main thread)
1. Ages free geometry entries; destroys retired structures and buffers older than `NUM_FRAMES + 1` frames.
2. Gets the compute command buffer (GPU zone `Ray scene`), a full barrier after the previous frames' use.
3. `updateChunks`: without `TerrainBuffers` sets `chunks_pending = 0` and stops. Removes `ChunkLit` from chunks that lost
   their `ChunkTriangles` (re-meshed). For `ChunkC + ChunkGPU + ChunkTriangles` without `ChunkLit` or `ChunkDestroying`
   whose counted slot is the current slot, nearest to the `Camera` first, at most `streaming.ray_chunks`: a chunk with
   0 triangles just gets `ChunkLit`; others queue a fast-trace build over the slot's vertices (position stride 32,
   non-indexed, opaque), take a geometry entry (one freed long enough ago, or a new one) with the vertices' address,
   and get `ChunkLit`. Stops when the frame's scratch memory is spent. Writes `chunks_lit` and `chunks_pending`
   (`ChunkReady` chunks not yet lit).
4. `updateMeshes`: publishes `RayMeshes::textures` to `Context::ray_textures`; for each mesh not built yet: one geometry
   per part (opaque, or no-duplicate any-hit for alpha tested leaves) and a table entry per part (vertex and index
   addresses, texture, cutoff, colour, kind, transmission, stride); stops on scratch exhaustion (`structures_pending`).
   Once: the unit AABB box structure. A table entry of kind Volume per new `RayBox`.
5. `updateAnimals`: for each `RayAnimals` entry with triangles: a refit (same counts, age under 240 + entity % 64 frames)
   or a fresh build (allow update, fast build), a Solid table entry for new animals; animals no longer listed are retired.
6. `flushBuilds`: records every queued build in one `buildAccelerationStructuresKHR`, then a barrier.
7. `gatherInstances`: chunks (mask Terrain); viewers = `Camera` and the headset (`VRRig`, `VRInput`), range = the larger
   `plant_geometry_range` of the active targets; for plants (`Transform + Plant`, when `RayPlantMeshes` exists): emplaces
   `PlantRayTransforms` once per plant (rows of its matrix); a plant is in when within the range (1.15 x to leave,
   `PlantInRays` tag) and placed with its species' mesh (mask Plants), else, when its species' volume is baked and
   `far_plants_in_rays`, as the box over the species bounds (mask Volumes); counts `plants_near`, `plants_far`. Listed
   animals (Dynamic); the `RayBake` mesh at its origin (mask Bake, sets `placed`); every `Transform + ModelRenderable`
   with a built `ModelC::ray_mesh` (Dynamic when its `RigidBody` is not static, else Static).
8. `buildTop`: copies the instances into the buffer of this compute ring slot (grown as needed), grows the top
   structure when needed (old one retired), records the top level build (GPU zone `Build top structure`) and a barrier
   to all commands; writes `instances`.

Scratch memory: builds of a frame share one buffer (32 MB at first, doubled past the largest need); a build that does
not fit waits for the next frame. Structure sizes add up in `LightingStats::structure_bytes`.

**onChunkGone** (`ChunkTriangles` destroyed: re-mesh or chunk destroyed): retires the chunk's structure and frees its
geometry entry after `NUM_FRAMES + 1` frames.

**Destructor**: disconnects, waits for the device, destroys all structures, clears `PlantInRays`, `PlantRayTransforms`,
`ChunkLit`, erases `RayBake`, `RayMeshes`, resets the `Context` ray fields.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `LightingStats` | context | RW | emplace, get |
| `RayMeshes` | context | RW | emplace, get, erase |
| `RayBake` | context | RW | emplace, find, erase |
| `RayAnimals` | context | R | find |
| `RayPlantMeshes` | context | R | find |
| `TerrainBuffers` | context | R | find |
| `RenderSettings` | context | R | find |
| `Camera` | context | R | find |
| `VRInput` | context | R | find |
| `VRRig` | context | R | find |
| `ChunkC` | component | R | view |
| `ChunkGPU` | component | R | view |
| `ChunkTriangles` | component | R | view, get, all_of, on_destroy |
| `ChunkReady` | tag | R | view |
| `ChunkDestroying` | tag | R | exclude |
| `ChunkLit` | tag | RW | view, emplace, remove, clear |
| `Transform` | component | R | view, get |
| `Plant` | component | R | view |
| `PlantRayTransforms` | component | RW | view, emplace, clear |
| `PlantInRays` | tag | RW | all_of, emplace, remove, clear |
| `ModelRenderable` | component | R | view |
| `ModelC` | component | R | try_get |
| `RigidBody` | component | R | try_get |

## Side effects

- GPU: acceleration structure buffers, scratch, geometry table, instance buffers; builds recorded in the compute
  command buffer. Writes `Context::tlas`, `ray_geometries`, `ray_textures` (the targets' view sets pick them up).

## Interactions

- After `Terrain` (meshes recorded earlier in the same compute buffer, `ChunkTriangles` read back), the vegetation,
  model and animal passes' updates (meshes, `RayAnimals`), `PlantVolumes::prepare` (`RayBake`).
- Before `ProbeVolume::update` (probes need `ChunkLit` and the structure) and `PlantVolumes::update`.
- Captures wait for `LightingStats::settled()`.

## Tests and scenes

`LIGHT.*` (`tests/unit/lighting.cpp`, CPU parts); captures `lighting.capture.json`, `lighting_animals.capture.json`,
`lighting_volumes.capture.json`, `lighting_torch.capture.json` (goldens use the fallback without rays).
