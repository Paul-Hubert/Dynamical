# Terrain

| | |
|---|---|
| Class | `dy::TerrainSys` (`src/renderer/terrain/terrain_sys.h`, `src/renderer/terrain/terrain_sys.cpp`) |
| Registered | `src/view/register_view.cpp` — scope Host, needs renderer yes |
| Params | none |
| Runs | host post (scenes list it in `"post"`, e.g. `base.scene.json`), after `ChunkManager` / `ChunkGenerator` filled the volumes in pre, before `Renderer::render()` submits the compute commands it records |

## Purpose

Turns the density volumes of the chunks (`ChunkVolume`, 67³ floats) into triangle meshes on the GPU with the marching
cubes compute shader. The meshes never come back to the CPU: each chunk gets a slot, i.e. a vertex buffer of
32768 triangles and one `VkDrawIndirectCommand` whose `vertexCount` the shader increments. The terrain and grass passes
draw the slots with `drawIndirect`. It is also where chunks marked `ChunkDestroying` are finally destroyed, and, with ray
tracing, where the triangle count of each mesh is read back (`ChunkTriangles`) for `RayScene`.

## Behaviour

**init**
1. Gets `Context*` from the context. Creates the storages of `ChunkGPU`, `ChunkReady`, `ChunkTriangles` so the render
   passes can view them from worker threads without creating them.
2. Allocates the indirect buffer (`max_slots` = 2048 commands, stride = `minStorageBufferOffsetAlignment` rounded, at
   least 16), and with ray tracing a host-visible read-back buffer of 2048 commands.
3. Allocates the density staging ring: `Compute::ringSize() * max_per_frame (8)` chunks of `chunk::num_values` floats,
   persistently mapped.
4. Reads `./resources/mclookup.bin` (the 256 x 16 edge table, must be 4096 bytes or it throws) into a uniform texel buffer.
5. Builds descriptor layouts (lookup set; per-slot set with vertices, indirect command, dynamic offset into staging),
   the compute pipeline from `resources/shaders/marchingcubes.comp.glsl.spv` with specialization constants local size
   (8, 4, 8) and `chunk::values`.
6. Emplaces `TerrainBuffers` with the indirect buffer and its stride (vertex buffers are appended per slot later).

**tick**
1. `frame_counter++`. Slots freed more than `NUM_FRAMES + 1` frames ago return to the free list (no frame in flight
   reads them any more).
2. With pending triangle counts: invalidates the read-back memory; for each count recorded at least `NUM_FRAMES`
   frames ago (its frame's fence was waited by `Renderer::prepare`), if the entity is valid and its `ChunkGPU::slot` is
   still the counted slot, `emplace_or_replace<ChunkTriangles>(vertexCount / 3, slot)`.
3. Destroys every `ChunkDestroying` entity that is not `ChunkGenerating` (a worker may still write its volume); its
   slot goes to the pending-free list.
4. Collects `ChunkC + ChunkVolume + ChunkMeshPending` entities not `ChunkDestroying`, sorted by squared distance from
   the `Camera` context variable (origin if absent). At most `RenderSettings::streaming.chunk_meshes` (clamped 1..8,
   8 without settings) are meshed this frame (partial sort).
5. For each: allocate a slot (free list, else a new one up to 2048: a GPU-only vertex buffer of
   `max_triangles * 3 * sizeof(TerrainVertex)` with storage + vertex usage, plus device address and acceleration
   structure input usage with ray tracing; its descriptor set; its buffer appended to `TerrainBuffers::vertices`).
   Out of slots logs `Terrain : out of chunk slots` and stops. Copies the densities into the staging ring entry
   `ring * 8 + i`, records `updateBuffer` resetting the slot's indirect command to (0, 1, 0, 0).
6. Barrier transfer → compute, one dispatch per chunk (`cubes / local_size` groups, push constants `pos * length`,
   `cube_size`, `max_vertices`, mode 0), barrier, then one 1x1x1 dispatch per chunk in mode 1 that clamps the vertex
   count of meshes that overflowed. GPU zone `Marching cubes`, plot `Chunks meshed`.
7. With ray tracing: copies each built slot's indirect command into the read-back buffer and remembers
   (entity, slot, frame); a barrier makes the vertices visible to the acceleration structure builds recorded later in
   the same command buffer by `RayScene`.
8. For each build: the previous slot (if any) is queued for freeing, `emplace_or_replace<ChunkGPU>(slot)`,
   `remove<ChunkTriangles>`, `emplace_or_replace<ChunkReady>`, `remove<ChunkMeshPending>`. The graphics submission of
   the frame waits on this compute submission, so the mesh is drawable in the same frame.

**destructor**: waits for the device, clears the `ChunkGPU`, `ChunkReady`, `ChunkTriangles` storages, erases
`TerrainBuffers`, destroys the slots and pipeline objects.

Invariants: a slot is never reused while a frame in flight may draw it (`NUM_FRAMES + 1` frames of delay); a triangle
count is only attached when the slot it counted is still the chunk's slot.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Context` | context | R | `ctx().get<Context*>()` |
| `TerrainBuffers` | context | W | emplace in init, vertex buffers appended, erased in destructor |
| `ChunkC` | component | R | view, get |
| `ChunkVolume` | component | R | view, get |
| `ChunkMeshPending` | tag | RW | view, remove |
| `ChunkDestroying` | tag | R | view / exclude |
| `ChunkGenerating` | tag | R | exclude |
| `ChunkGPU` | component | RW | try_get, emplace_or_replace |
| `ChunkReady` | tag | W | emplace_or_replace |
| `ChunkTriangles` | component | W | emplace_or_replace, remove |
| `Camera` | context | R | find |
| `RenderSettings` | context | R | find (`streaming.chunk_meshes`) |

## Side effects

- Destroys chunk entities (`reg.destroy`) that are `ChunkDestroying` and not `ChunkGenerating`; their `on_destroy`
  hooks fire (e.g. `RayScene` releases the chunk's structure through `ChunkTriangles`).
- GPU: records into `ctx.compute`'s command buffer of the frame; allocates up to 2048 vertex buffers (each 3 MB).
- Files: `resources/mclookup.bin`, `resources/shaders/marchingcubes.comp.glsl.spv`.
- Logs a warning when slots run out.

## Interactions

- Before: `ChunkManager` (marks `ChunkDestroying`, creates chunks) and `ChunkGenerator` (fills `ChunkVolume`, adds
  `ChunkMeshPending`).
- After: `Renderer::render()` updates `SoilMaps`, the grass height maps (`GrassPass::update`), `RayScene` (reads
  `ChunkTriangles`) and records the terrain and grass passes which read `ChunkGPU`, `ChunkReady`, `TerrainBuffers`.
- `ProbeVolume` gives bricks to chunks with `ChunkLit` (set by `RayScene` from `ChunkTriangles`).

## Tests and scenes

No unit test (needs a GPU). The marching cubes shader mirrors `MarchingCubes::vertexNormal` and `groundCurve`
covered by `TERRAIN.*` (`tests/unit/terrain_normals.cpp`). Covered visually by the captures of `base`
(`tests/capture/base.capture.json`, `grass.capture.json`) and the lighting captures.
