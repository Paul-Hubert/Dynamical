---
title: "renderer:RayScene"
kind: renderer
generated: tools/gen_reference.py
class: "RayScene"
scope: ""
---
# renderer:RayScene

With ray tracing only: builds the bottom-level acceleration structures (chunks, pass meshes, animals, the unit box of far plants) and every frame the top-level structure and geometry table the shaders trace.

| | |
|---|---|
| Kind | renderer |
| Class | `RayScene` |
| Needs renderer | yes |
| Sources | [`src/renderer/lighting/ray_scene.h:41`](../../../src/renderer/lighting/ray_scene.h#L41), [`src/renderer/lighting/ray_scene.cpp:39`](../../../src/renderer/lighting/ray_scene.cpp#L39), [`src/renderer/lighting/ray_scene.cpp:219`](../../../src/renderer/lighting/ray_scene.cpp#L219), [`src/renderer/lighting/ray_scene.cpp:476`](../../../src/renderer/lighting/ray_scene.cpp#L476), [`src/renderer/lighting/ray_scene.cpp:642`](../../../src/renderer/lighting/ray_scene.cpp#L642) |

## Functionality

Exists only when `ctx.device.ray.enabled()` (src/renderer/renderer.cpp:67).

**Construction** (src/renderer/lighting/ray_scene.cpp:39): storages `ChunkLit`, `ChunkTriangles`, `PlantInRays`, `PlantRayTransforms`; connects `on_destroy<ChunkTriangles>` to `onChunkGone` (retires the chunk's structure and frees its geometry entry); emplaces `LightingStats`, `RayMeshes` and `RayBake`; adds geometry entry 0 (terrain) and a top level of 4096 instances (`ctx.tlas`).

**update()** (line 642, main thread, after the pass updates and `PlantVolumes::prepare`): retires structures older than NUM_FRAMES + 1 frames, records into the frame's compute command buffer (GPU zone `Ray scene`) after a full barrier:
- `updateChunks` (line 219): removes `ChunkLit` from chunks that lost `ChunkTriangles` (remeshed). Chunks with `ChunkC`, `ChunkGPU`, `ChunkTriangles` (matching slot) and no `ChunkLit`/`ChunkDestroying` are built nearest to the `Camera` first, at most `RenderSettings::streaming.ray_chunks` a frame (8 without settings), straight from the slot's vertex buffer (non-indexed, stride 32); empty chunks just get `ChunkLit`. Writes `LightingStats::chunks_lit` and `chunks_pending` (ChunkReady without ChunkLit).
- `updateMeshes` (line 292): a structure for each new `RayMeshes` mesh (parts opaque or alpha-tested with no-duplicate any-hit), its entries in the geometry table; `ctx.ray_textures` = `RayMeshes::textures`; the unit AABB box once; a table entry per `RayBox`. `LightingStats::structures_pending` = meshes waiting for scratch memory.
- `updateAnimals` (line 394): from `RayAnimals`, a structure per new animal, a refit for known ones (rebuilt after ~240 frames), released when no longer listed.
- builds are flushed with a shared scratch buffer (32 MB first).
- `gatherInstances` (line 476): chunks (mask Terrain); plants (`Transform` + `Plant`): each gets `PlantRayTransforms` once (rows of its matrix); within `lighting[].plant_geometry_range` of a viewer (camera, running headset via `VRRig`; leaving at 1.15x) a plant gets `PlantInRays` and its species mesh instance (mask Plants), farther its species box over its bounds when baked and `far_plants_in_rays` (mask Volumes); `LightingStats::plants_near/plants_far`; animals (Dynamic); the `RayBake` mesh at its origin (mask Bake, sets `placed`); models (`Transform` + `ModelRenderable` -> `ModelC::ray_mesh`), Dynamic when the entity has a non-static `RigidBody`, else Static.
- `buildTop` (line 590): copies instances to this compute ring slot's buffer, grows the top level when needed, builds it, barrier, `LightingStats::instances`.

## Lifecycle

### `update`

Main thread, records into the compute command buffer of the frame (line 642).

### `construct`

Storages, on_destroy<ChunkTriangles> signal, emplaces LightingStats, RayMeshes, RayBake, top level (src/renderer/lighting/ray_scene.cpp:39).

### `destroy`

Disconnects the signal, waits idle, destroys structures, clears PlantInRays, PlantRayTransforms, ChunkLit, erases RayBake and RayMeshes (line 671). LightingStats stays.

## Expected behaviour

- Absent without ray tracing: no LightingStats, RayMeshes, RayBake, ChunkLit, PlantInRays.
- A chunk is in the rays (ChunkLit) only after its triangle count came back from the GPU (ChunkTriangles, a few frames after meshing).
- LightingStats::settled() is false while chunks, meshes, plant volumes or probes are pending; captures wait for it.
- Plants do not move: their instance transforms are computed once (PlantRayTransforms).
- Moving models (non-static RigidBody) are masked Dynamic and left out of the probe rays.

## Ordering

After every pass update (their RayMeshes/RayAnimals additions are built the same frame) and after PlantVolumes::prepare (RayBake request); before ProbeVolume::update and PlantVolumes::update which trace the scene it builds. Needs ChunkTriangles from the `Terrain` system.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`ChunkC`](../components/ChunkC.md) | **R** (read) | view | chunk centre for the build order |
| [`ChunkGPU`](../components/ChunkGPU.md) | **R** (read) | view | slot; must match ChunkTriangles::slot |
| [`ChunkTriangles`](../components/ChunkTriangles.md) | **R** (read) | view, get, all_of, on_destroy | triangle count and slot of the counted mesh; its destruction retires the chunk's structure |
| [`ChunkReady`](../components/ChunkReady.md) | **R** (read) | view | pending count (LightingStats::chunks_pending) |
| [`ChunkDestroying`](../components/ChunkDestroying.md) | **R** (read) | view | exclude filter |
| [`ChunkLit`](../components/ChunkLit.md) | **RW** (readwrite) | view, emplace, remove, erase | marks chunks whose structure is in the scene; removed when stale; cleared at destruction |
| [`Plant`](../components/Plant.md) | **R** (read) | view | species of each plant |
| [`Transform`](../components/Transform.md) | **R** (read) | view, get | plant and model matrices |
| [`PlantRayTransforms`](../components/PlantRayTransforms.md) | **RW** (readwrite) | view, emplace, erase | instance rows of each plant, computed once; box rows recomputed when the species box changes |
| [`PlantInRays`](../components/PlantInRays.md) | **RW** (readwrite) | all_of, emplace, remove, erase | plants within the plant geometry range (hysteresis) |
| [`ModelRenderable`](../components/ModelRenderable.md) | **R** (read) | view | model entity of an instance |
| [`ModelC`](../components/ModelC.md) | **R** (read) | try_get | ray_mesh of the model |
| [`RigidBody`](../components/RigidBody.md) | **R** (read) | try_get | motion: Static or moving |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`LightingStats`](../components/LightingStats.md) | **W** (write) | emplace, get | chunks_lit, chunks_pending, structures_pending, structure_bytes (added per queued build), plants_near, plants_far, instances |
| [`RayMeshes`](../components/RayMeshes.md) | **RW** (readwrite) | emplace, get, erase | meshes, boxes, textures given by the passes |
| [`RayBake`](../components/RayBake.md) | **RW** (readwrite) | emplace, find, erase | reads mesh/origin, writes placed |
| [`RayAnimals`](../components/RayAnimals.md) | **R** (read) | find | animals skinned this frame |
| [`RayPlantMeshes`](../components/RayPlantMeshes.md) | **R** (read) | find | mesh and box of each species |
| [`TerrainBuffers`](../components/TerrainBuffers.md) | **R** (read) | find | vertex buffer of each slot |
| [`RenderSettings`](../components/RenderSettings.md) | **R** (read) | find | streaming.ray_chunks, lighting[].plant_geometry_range, far_plants_in_rays |
| [`Camera`](../components/Camera.md) | **R** (read) | find | build order and desktop viewer |
| [`VRInput`](../components/VRInput.md) | **R** (read) | find | headset viewer |
| [`VRRig`](../components/VRRig.md) | **R** (read) | find | headset viewer placement |

## Side effects

- GPU acceleration structure builds and refits recorded in the compute command buffer each frame
- GPU memory allocations (scratch, structures, geometry table, instance buffers)
- Entt signal on ChunkTriangles destruction
- Tracy GPU zones `Ray scene`, `Build bottom structures`, `Build top structure`

## Tests

- LIGHT.* tests/unit/lighting.cpp
- captures tests/capture/lighting*.capture.json

## See also

- [docs/lighting.md](../../lighting.md)
- [docs/lighting/built.md](../../lighting/built.md)

