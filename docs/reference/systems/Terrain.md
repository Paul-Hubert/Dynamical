---
title: "Terrain"
kind: system
generated: tools/gen_reference.py
class: "TerrainSys"
scope: "Host"
---
# Terrain

Meshes chunk densities on the GPU with the marching cubes compute shader, owns the per-chunk vertex buffers and indirect draws, and destroys unloaded chunk entities.

| | |
|---|---|
| Kind | system |
| Class | `TerrainSys` |
| Scope | Host |
| Needs renderer | yes |
| Sources | [`src/renderer/terrain/terrain_sys.h:47`](../../../src/renderer/terrain/terrain_sys.h#L47), [`src/renderer/terrain/terrain_sys.cpp:39`](../../../src/renderer/terrain/terrain_sys.cpp#L39), [`src/renderer/terrain/terrain_sys.cpp:167`](../../../src/renderer/terrain/terrain_sys.cpp#L167), [`src/renderer/terrain/terrain_sys.cpp:211`](../../../src/renderer/terrain/terrain_sys.cpp#L211), [`src/renderer/terrain/terrain_sys.cpp:371`](../../../src/renderer/terrain/terrain_sys.cpp#L371), [`src/renderer/shaders/marchingcubes.comp.glsl`](../../../src/renderer/shaders/marchingcubes.comp.glsl) |

## Functionality

The GPU side of the terrain, a post-tick system that records into the frame's compute command buffer (`ctx.compute`).

**init** (`src/renderer/terrain/terrain_sys.cpp:39`): gets the renderer `Context*` context variable, pre-creates the `ChunkGPU`, `ChunkReady` and `ChunkTriangles` storages (so passes can view them from worker threads), and allocates: an indirect buffer of `max_slots` (2048) `DrawIndirectCommand`s; with ray tracing (`device.ray.enabled()`) a mapped readback buffer for the vertex counts; a mapped staging ring of `ringSize * max_per_frame` (8) chunk density arrays; the 256 x 16 marching cubes edge table from `./resources/mclookup.bin` (throws when missing) as a uniform texel buffer; the descriptor layouts, and the compute pipeline `marchingcubes.comp.glsl.spv` (local size 8x4x8, `values` = 67 as specialization constants). It emplaces the `TerrainBuffers` context variable (indirect buffer and stride; vertex buffers are appended per slot).

**tick** (`src/renderer/terrain/terrain_sys.cpp:211`):
1. Slots freed more than `NUM_FRAMES + 1` frames ago return to the free list (frames in flight may still draw them).
2. With ray tracing, for meshes counted at least `NUM_FRAMES` frames ago, the readback buffer is invalidated and `ChunkTriangles{vertexCount / 3, slot}` is set on the chunk if it still holds that slot (used by `RayScene` to build acceleration structures).
3. **Destruction**: every entity with `ChunkDestroying` and without `ChunkGenerating` has its GPU slot queued for freeing and is `reg.destroy`ed. This is where chunk entities end, which fires the `on_destroy` hooks of what they hold (`ChunkForest` / `ChunkPlants` destroy their plants, `RayScene` drops the chunk's structure).
4. **Meshing**: chunks with `ChunkC` + `ChunkVolume` + `ChunkMeshPending` (not destroying) are sorted by distance to the desktop `Camera` and the nearest `RenderSettings::streaming.chunk_meshes` (clamped 1..8; 8 without settings) are taken. For each: a slot is allocated (new slots create a 32768-triangle vertex buffer, storage + vertex usage, plus device address / AS build input with ray tracing, and a descriptor set; warning and stop at 2048 slots), the densities are copied into the staging ring, and the slot's indirect command is reset by a `vkCmdUpdateBuffer`. After a transfer->compute barrier, one dispatch of 8x16x8 groups per chunk (push constants: chunk origin, cube size 4, max vertices, mode 0) writes `TerrainVertex`es (position, octahedral normal, ground curve) and the vertex count; a second dispatch per chunk (mode 1) clamps counts that overflowed. With ray tracing the indirect commands are copied to the readback buffer and a barrier makes the vertices visible to the acceleration structure builds that follow.
5. Each meshed chunk: a previous slot (re-mesh) is queued for freeing, `ChunkGPU{slot}` and `ChunkReady` are set, `ChunkTriangles` and `ChunkMeshPending` removed. Graphics waits on this frame's compute submission, so the mesh is drawable this frame by `TerrainPass` and `GrassPass` through `TerrainBuffers`.

**Destructor**: waits for the device to be idle, clears the `ChunkGPU`, `ChunkReady`, `ChunkTriangles` storages, erases `TerrainBuffers` and destroys its Vulkan objects.

## Lifecycle

### `init`

Creates GPU buffers (indirect, readback, staging ring, edge table), descriptor layouts/pool, the marching cubes compute pipeline; emplaces `TerrainBuffers`; pre-creates the chunk GPU storages.

### `tick`

Recycles old slots, reads back triangle counts, destroys chunks tagged `ChunkDestroying`, meshes up to `streaming.chunk_meshes` pending chunks nearest the camera into GPU slots, sets `ChunkGPU` / `ChunkReady`.

## Expected behaviour

- A chunk with `ChunkVolume` + `ChunkMeshPending` gets `ChunkGPU` + `ChunkReady` within a few frames (at most 8 chunks meshed per frame, nearest first).
- Every chunk tagged `ChunkDestroying` is destroyed the first frame no generation job runs on it; its slot is reused only after `NUM_FRAMES + 1` frames.
- `ChunkTriangles::slot` always equals the `ChunkGPU::slot` it was counted for; it is only present with ray tracing.
- Chunks whose mesh exceeds 32768 triangles are clamped, not corrupted.
- Without this system chunks tagged `ChunkDestroying` would never be destroyed.

## Ordering

Host **post** tick (registered with `needs_renderer`), after every pre-tick system (ChunkManager, ChunkGenerator, Forest, ...) and before `Renderer::render()`, whose passes draw the meshes recorded here; `SoilMaps::update` and `GrassPass::update` bake per-chunk maps for `ChunkGPU` + `ChunkReady` chunks. Scenes: `base`, `forest`, `forest_walk`, `forest_torch`, `forest_herds`, `forest_herds_watch`, `tautavel_walk`, `tautavel_walk_torch`, `vegetation_test`, `animals_test`, `animals_gait`, `ik_walk_terrain`, `player_fps`, `player_vr`, `player_horse`, `sphere_view`, `sphere_view_heuristic`, `vr_roller`, `wheel_view`, `walker_terrain_view`, `walker_demo_terrain_view`, `animal_terrain_view`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`ChunkC`](../components/ChunkC.md) | **RW** (readwrite) | view, get, destroy_entity | chunk position: push constants and distance sort; chunk entities tagged `ChunkDestroying` are destroyed with every component they hold (`ChunkVolume`/`ChunkEmpty`, `ChunkGenerated`, `ChunkGPU`, `ChunkReady`, `ChunkForest`, `ChunkPlants`, ...), which fires their on_destroy hooks |
| [`ChunkVolume`](../components/ChunkVolume.md) | **RW** (readwrite) | view, get, destroy_entity | densities copied into the staging ring; destroyed with the chunk |
| [`ChunkMeshPending`](../components/ChunkMeshPending.md) | **RW** (readwrite) | view, remove | chunks waiting for a dispatch; removed once dispatched |
| [`ChunkDestroying`](../components/ChunkDestroying.md) | **RW** (readwrite) | view, destroy_entity | selects chunks to destroy (and destroys them), excludes them from meshing |
| [`ChunkGenerating`](../components/ChunkGenerating.md) | **R** (read) | view | excluded: a chunk still being generated is not destroyed yet |
| [`ChunkGPU`](../components/ChunkGPU.md) | **RW** (readwrite) | try_get, emplace_or_replace, erase | slot of the chunk's mesh; old slot queued for freeing; storage cleared (`reg.clear`) in the destructor |
| [`ChunkReady`](../components/ChunkReady.md) | **W** (write) | emplace_or_replace, erase | the mesh is drawable; storage cleared (`reg.clear`) in the destructor |
| [`ChunkTriangles`](../components/ChunkTriangles.md) | **W** (write) | emplace_or_replace, remove, erase | triangle count read back (ray tracing); removed on re-mesh; storage cleared (`reg.clear`) in the destructor |
| [`ChunkEmpty`](../components/ChunkEmpty.md) | **W** (write) | destroy_entity | destroyed with the chunk |
| [`ChunkGenerated`](../components/ChunkGenerated.md) | **W** (write) | destroy_entity | destroyed with the chunk |
| [`ChunkForest`](../components/ChunkForest.md) | **W** (write) | destroy_entity | destroyed with the chunk: Forest's hook destroys the plants |
| [`ChunkPlants`](../components/ChunkPlants.md) | **W** (write) | destroy_entity | destroyed with the chunk: VegetationScatter's hook destroys the plants |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Context`](../components/Context.md) | **R** (read) | get | `Context*`: device, compute command buffer and ring, GPU profiler |
| [`TerrainBuffers`](../components/TerrainBuffers.md) | **RW** (readwrite) | emplace, get, erase | emplaced in init; vertex buffer of each new slot appended; erased in the destructor |
| [`Camera`](../components/Camera.md) | **R** (read) | find | `position`: meshing priority |
| [`RenderSettings`](../components/RenderSettings.md) | **R** (read) | find | `streaming.chunk_meshes`: chunks meshed per frame |

## Side effects

- GPU allocations (VMA) and Vulkan pipeline/descriptor creation
- Records compute dispatches, buffer updates and copies into the frame's compute command buffer
- Reads `./resources/mclookup.bin` and `./resources/shaders/marchingcubes.comp.glsl.spv`
- Destroys chunk entities
- Logs `Terrain : out of chunk slots`
- Tracy zone `Mesh chunks`, GPU zone `Marching cubes`, plot `Chunks meshed`

## Scenes

| Scene | Lane |
|---|---|
| `animal_terrain_view` | host.post |
| `animals_gait` | host.post |
| `animals_test` | host.post |
| `base` | host.post |
| `forest` | host.post |
| `forest_herds` | host.post |
| `forest_herds_watch` | host.post |
| `forest_torch` | host.post |
| `forest_walk` | host.post |
| `ik_walk_terrain` | host.post |
| `player_fps` | host.post |
| `player_horse` | host.post |
| `player_vr` | host.post |
| `sphere_view` | host.post |
| `sphere_view_heuristic` | host.post |
| `tautavel_walk` | host.post |
| `tautavel_walk_torch` | host.post |
| `vegetation_test` | host.post |
| `vr_roller` | host.post |
| `walker_demo_terrain_view` | host.post |
| `walker_terrain_view` | host.post |
| `wheel_view` | host.post |

## Tests

- TERRAIN.* tests/unit/terrain_normals.cpp (the CPU mirror of the shader)
- tests/capture/base.capture.json
- tests/capture/lighting.capture.json

## See also

- [CLAUDE.md (Terrain)](../../../CLAUDE.md)
- [docs/ground.md](../../ground.md)
- [docs/lighting.md](../../lighting.md)

