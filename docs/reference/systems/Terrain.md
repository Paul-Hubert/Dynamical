# Terrain

`TerrainSys` · [`src/renderer/terrain/terrain_sys.cpp`](../../../src/renderer/terrain/terrain_sys.cpp) · scope Host · renderer yes · folder [src/renderer/terrain](../folders/src/renderer/terrain/README.md)

Turns the density volumes of the chunks into triangle meshes on the GPU. It records the marching cubes compute shader into the compute command buffer of the frame, keeps one vertex buffer and one indirect draw command per chunk slot, and publishes them as the `TerrainBuffers` context variable that the terrain and grass passes draw from. It is also the system that destroys chunk entities once they are marked `ChunkDestroying`.

## Behaviour

**Constructor**: nothing.

**init**
1. Gets `Context*` (the renderer must exist: `needs_renderer`).
2. Creates the storages of `ChunkGPU`, `ChunkReady` and `ChunkTriangles`, so the render passes can view them from the recording threads without creating a storage there.
3. Notes whether ray tracing is on (`device.ray.enabled()`).
4. Creates the indirect buffer: 2048 (`max_slots`) `vk::DrawIndirectCommand`, stride aligned to `minStorageBufferOffsetAlignment` (at least 16). With ray tracing, a GPU-to-CPU readback buffer of one command per slot.
5. Creates the density staging ring: a mapped CPU-to-GPU buffer of `ringSize() x 8` chunks of 67³ floats (one ring part per compute command buffer, so a part is only rewritten when the GPU is done with it).
6. Reads `./resources/mclookup.bin` (256 x 16 signed bytes, the edge table) into a uniform texel buffer. Throws `std::runtime_error` when the file is missing or not 4096 bytes.
7. Creates the descriptor pool and layouts (set 0: the lookup table; set 1 per slot: vertices, indirect command, densities as a dynamic storage buffer) and the compute pipeline from `resources/shaders/marchingcubes.comp.glsl.spv`, local size 8 x 4 x 8, specialised with the number of density values.
8. Emplaces `TerrainBuffers { indirect, indirect_stride, vertices = {} }`.

**tick** (post tick, once a frame, before `Renderer::render` submits the compute work)
1. `frame_counter++`. Slots freed more than `NUM_FRAMES + 1` frames ago go back to the free list: no frame in flight reads them any more.
2. Ray tracing only: for every mesh counted at least `NUM_FRAMES` frames ago (its frame's fence was waited for by `Renderer::prepare`), reads the readback buffer and `emplace_or_replace<ChunkTriangles>{vertexCount / 3, slot}`, if the entity is still valid and still holds that slot.
3. Every entity with `ChunkDestroying` and without `ChunkGenerating` (no worker writes its volume any more): its slot is queued to be freed, the entity is destroyed.
4. Gathers the entities with `ChunkC`, `ChunkVolume`, `ChunkMeshPending` and not `ChunkDestroying`, sorted by squared distance from the `Camera` context variable's position (origin without a camera). Keeps the nearest `RenderSettings::streaming.chunk_meshes` (clamped to 1..8; 8 without settings). Returns when there are none.
5. In the compute command buffer of the frame (GPU zone "Marching cubes"), for each chunk: allocates a slot (a freed one, else a new one with its 3 x 32768-vertex buffer and descriptor set, appended to `TerrainBuffers::vertices`; at 2048 slots it logs "Terrain : out of chunk slots" and stops), copies the densities into the staging ring, resets the slot's indirect command to `{0, 1, 0, 0}` with `updateBuffer`.
6. Barrier transfer -> compute, then one dispatch per chunk (`cubes / local_size` groups, push constants: chunk position in world units, cube size, max vertices, mode 0), barrier, then one 1-invocation dispatch per chunk in mode 1 that clamps the vertex count of a mesh that overflowed its buffer.
7. Ray tracing only: copies each new indirect command to the readback buffer (to be read in step 2 three frames later) and adds a barrier so that the acceleration structure builds recorded later in the same compute buffer (`RayScene`) see the vertices.
8. For each meshed chunk: the old slot (if any) is queued to be freed, `emplace_or_replace<ChunkGPU>{slot}`, `remove<ChunkTriangles>`, `emplace_or_replace<ChunkReady>`, `remove<ChunkMeshPending>`. The graphics submit of this frame waits on the compute submit, so the mesh is drawn the same frame.

**Destructor** (there is no `finish`): waits for the device to be idle, clears `ChunkGPU`, `ChunkReady`, `ChunkTriangles` from every entity, erases `TerrainBuffers`, destroys the slots' buffers and the Vulkan objects.

**Edge cases**
- A chunk meshed again keeps drawing its old mesh until the new one is recorded; the old slot is reused only after `NUM_FRAMES + 1` frames.
- A mesh with more than 32768 triangles is clamped, not reallocated.
- Without `ChunkMeshPending` entities (no `ChunkManager` / `ChunkGenerator`) the system only creates its buffers.
- With ray tracing a chunk has no `ChunkTriangles` for `NUM_FRAMES` frames after each mesh, so it is out of the rays for that long (`RayScene` removes its `ChunkLit`).

## Parameters

| Param | Default | Meaning |
|---|---|---|
| none | | |

Tunables are constants: `max_per_frame = 8`, `max_slots = 2048`, `max_triangles = 32768`, and `RenderSettings::streaming.chunk_meshes` (set by the graphics level).

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [ChunkC](../components/ChunkC.md) | read | tick | position for the push constants, centre for the distance sort |
| [ChunkVolume](../components/ChunkVolume.md) | read | tick | the 67³ densities copied into the staging ring |
| [ChunkMeshPending](../components/ChunkMeshPending.md) | read, remove | tick | the work list; removed once recorded |
| [ChunkDestroying](../components/ChunkDestroying.md) | read, destroy | tick | entities to destroy |
| [ChunkGenerating](../components/ChunkGenerating.md) | read | tick | excluded from destruction while a worker fills the volume |
| [ChunkGPU](../components/ChunkGPU.md) | create, read, write, remove | init, tick, finish | slot of the mesh; storage made in init, cleared in the destructor |
| [ChunkReady](../components/ChunkReady.md) | create, remove | init, tick, finish | the mesh can be drawn |
| [ChunkTriangles](../components/ChunkTriangles.md) | create, remove | init, tick, finish | ray tracing: triangle count read back; removed on re-mesh |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [Context*](../components/Context.md) | read | init, tick, finish | device, compute command buffer, ray tracing flag, profiler |
| [TerrainBuffers](../components/TerrainBuffers.md) | create, readwrite, remove | init, tick, finish | published buffers; a vertex buffer appended per new slot |
| [Camera](../components/Camera.md) | read | tick | nearest chunks first |
| [RenderSettings](../components/RenderSettings.md) | read | tick | `streaming.chunk_meshes` |

## Side effects

- Reads `./resources/mclookup.bin`; throws when it is missing or wrong.
- GPU memory: indirect buffer (2048 commands), staging ring (`ringSize() x 8` chunks of 67³ floats), up to 2048 vertex buffers of 3 MB each (32-byte `TerrainVertex`), readback buffer with ray tracing. With ray tracing the vertex buffers also have device addresses and acceleration-structure-input usage.
- Records compute work (dispatches, `updateBuffer`, copies, barriers) into `ctx.compute`'s current command buffer, which `Renderer::render` submits.
- Destroys chunk entities. Other systems' `on_destroy` handlers run then (for example `RayScene::onChunkGone` through `ChunkTriangles`).
- Log warning "Terrain : out of chunk slots".
- Profiler: zone "Mesh chunks", plot "Chunks meshed", GPU zone "Marching cubes".

## Order and dependencies

- Runs in the **post** list of the host (`"post": ["Terrain"]`), after `ChunkManager` (marks chunks to mesh or destroy) and `ChunkGenerator` (fills `ChunkVolume`, adds `ChunkMeshPending`) in the pre list.
- Must run before `Renderer::render()`: the passes draw the `ChunkReady` chunks, `SoilMaps` and `GrassPass` bake their per-chunk maps when `ChunkGPU` + `ChunkReady` appear, and `RayScene` builds its structures from `TerrainBuffers` in the same compute command buffer, after the marching cubes.
- Needs the renderer (`needs_renderer = true`); `TerrainBuffers` is absent without this system, and the terrain and grass passes then draw nothing.
- Scenes: `base` and the scenes that include or copy its host lists, among them `forest`, `forest_walk`, `forest_herds`, `forest_herds_watch`, `forest_torch`, `tautavel_walk`, `tautavel_walk_torch`, `vegetation_test`, `animals_test`, `animals_gait`, `ik_walk_terrain`, `player_fps`, `player_vr`, `player_horse`, `sphere_view`, `sphere_view_heuristic`, `vr_roller`, `wheel_view`, `walker_terrain_view`, `walker_demo_terrain_view`, `animal_terrain_view`.

## Tests

- `T2.4` (`tests/unit/base_scene.cpp`): the base scene's post list is `["Terrain"]` (with a stub of the system).
- `TERRAIN.1`, `TERRAIN.2` (`tests/unit/terrain_normals.cpp`): the vertex normals of the CPU mirror (`MarchingCubes::vertexNormal`) of what `marchingcubes.comp.glsl` writes.
- The visual captures (`V0.*`, `V1.1`, `V2.*` on `tests/capture/base.capture.json`, and the lighting and grass captures) draw meshes made by this system; no unit test runs the GPU path.
