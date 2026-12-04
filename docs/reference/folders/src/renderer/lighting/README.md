# src/renderer/lighting

The lighting on the GPU (docs: [lighting](../../../../../lighting.md), [what was built](../../../../../lighting/built.md)). `Lights` is always there; everything else only exists where the device has ray queries (`ctx.device.ray.enabled()`, off with `ray_tracing=false`). None of these are systems: the `Renderer` owns them and calls them in `render()`, on the main thread, after the passes' `update()`.

## Files

| File | What it is |
|---|---|
| [`lights.h`](../../../../../../src/renderer/lighting/lights.h), [`lights.cpp`](../../../../../../src/renderer/lighting/lights.cpp) | `Lights`: the `LightsUBO` of the frame (view set binding 3): sun or moon direction and colour, sky colours, ambient, open-sky probe light, frame counter and time, the 8 `PointLight`s nearest to a viewer. Emplaces a default `Sky` when the scene has none. `lightingView()`: `ViewUBO::lighting` of a target from `RenderSettings::lighting` |
| [`ray_meshes.h`](../../../../../../src/renderer/lighting/ray_meshes.h) | The hand-off types between the passes and the rays: `RayMesh`, `RayBox`, and the context variables `RayMeshes`, `RayBake`, `RayPlantMeshes`, `PlantVolumeSet`, `RayAnimals`; the components `PlantInRays`, `PlantRayTransforms` |
| [`ray_scene.h`](../../../../../../src/renderer/lighting/ray_scene.h), [`ray_scene.cpp`](../../../../../../src/renderer/lighting/ray_scene.cpp) | `RayScene`: bottom level structures for chunks (from `ChunkTriangles` and the slot's vertex buffer, up to `streaming.ray_chunks` a frame), for each `RayMeshes` mesh, for each `RayAnimals` animal (refitted, rebuilt every ~240 frames), a unit AABB for far plants; the top level structure rebuilt every frame; the geometry table (binding 5). Tag `ChunkLit` |
| [`probe_volume.h`](../../../../../../src/renderer/lighting/probe_volume.h), [`probe_volume.cpp`](../../../../../../src/renderer/lighting/probe_volume.cpp) | `ProbeVolume`: a brick of 65³ probes per lit chunk, 8 bricks a page, up to 8 pages; traces `probe_rays_per_frame` rays a frame (`probe_update.rt.comp`): new bricks first, probes near torches, then a schedule that favours near bricks, and the open air of one brick (bindings 7 to 9) |
| [`plant_volumes.h`](../../../../../../src/renderer/lighting/plant_volumes.h), [`plant_volumes.cpp`](../../../../../../src/renderer/lighting/plant_volumes.cpp) | `PlantVolumes`: per species taller than 2 m, three 3D textures (density, colour, normal), baked a few slices a frame (`plant_bake.rt.comp`) against the species placed alone through `RayBake`; then mips, a `RayBox` in `RayMeshes`, an entry of `PlantVolumeSet` (bindings 10 to 12) |
| [`sun_visibility.h`](../../../../../../src/renderer/lighting/sun_visibility.h), [`sun_visibility.cpp`](../../../../../../src/renderer/lighting/sun_visibility.cpp) | `SunVisibility`: one per render target. The scene render pass (colour, sun, depth), rays to the sun's disc per pixel (`sun_visibility.rt.frag`), resolved over time with the previous frame's view (`sun_resolve.frag`, two visibility images in turn), and the composite into the target's image (`composite.frag`) |

## Order in a frame

All in `Renderer::render()`, after `Lights::update`, `TreeShade::update`, `SoilMaps::update` and every pass' `update()`:

1. `PlantVolumes::prepare()`: picks the species to bake, writes `RayBake::mesh` and `origin`.
2. `RayScene::update()`: in the compute command buffer, after the marching cubes (`TerrainSys`) and the animal skinning (`AnimalPass::update`): chunk structures, mesh structures, animal structures, then the instances (chunks, plants near a viewer as meshes or far as boxes, animals, the bake mesh, models) and the top level build. Writes `Context::tlas`, `ray_geometries`, `ray_textures`.
3. `ProbeVolume::update(time)`: syncs bricks with the lit chunks, writes its own view set, dispatches the probe updates.
4. `PlantVolumes::update(probe view set)`: if `RayBake::placed`, dispatches the next slices; when done, mips and publishes the volume.

Then the targets write their view sets (`Context::writeViewSet` takes the handles above) and record; `SunVisibility::trace` and `composite` run inside each target's command buffer.

## ECS access (summary)

| Object | Components | Context variables |
|---|---|---|
| `Lights` | read `Transform`, `PointLight` | create-if-missing + read `Sky`; read `Camera`, `VRInput`, `VRRig`; `RenderSettings` via `lightingView` |
| `RayScene` | create/read/remove `ChunkLit`, `PlantInRays`, `PlantRayTransforms`; observe + read `ChunkTriangles`; read `ChunkC`, `ChunkGPU`, `ChunkReady`, `ChunkDestroying`, `Transform`, `Plant`, `ModelRenderable`, `ModelC`, `RigidBody` | create `LightingStats`, `RayMeshes`, `RayBake` (the last two erased with it); read `RayPlantMeshes`, `RayAnimals`, `TerrainBuffers`, `Camera`, `VRInput`, `VRRig`, `RenderSettings` |
| `ProbeVolume` | read `ChunkC`, `ChunkVolume`, `ChunkLit`, `ChunkDestroying`, `Transform`, `Plant`, `PointLight` | readwrite `LightingStats`; read `VegetationLibrary`, `RenderSettings`, `Camera`, `VRInput`, `VRRig` |
| `PlantVolumes` | | create/readwrite/remove `PlantVolumeSet`; readwrite `RayPlantMeshes`, `RayMeshes`, `RayBake`, `LightingStats`; read `RenderSettings`, `VegetationLibrary` |
| `SunVisibility` | | |

Exact notes in [`_data/renderer.json`](../../../../_data/renderer.json). `LightingStats` (defined in `src/logic/components/lighting_stats.h`) is what captures wait on (`settled()`).

## Components and context variables defined here

[ChunkLit](../../../../components/ChunkLit.md), [PlantInRays](../../../../components/PlantInRays.md), [PlantRayTransforms](../../../../components/PlantRayTransforms.md), [RayMeshes](../../../../components/RayMeshes.md), [RayBake](../../../../components/RayBake.md), [RayPlantMeshes](../../../../components/RayPlantMeshes.md), [PlantVolumeSet](../../../../components/PlantVolumeSet.md), [RayAnimals](../../../../components/RayAnimals.md).

## Around it

Parent: [src/renderer](../README.md). The CPU side of the probes and the sky is in `src/logic/lighting` and `src/logic/sky`; the shaders in [shaders](../shaders/README.md) (`*.rt.*.glsl`, `include/rays.glsl`, `include/probes.glsl`). Tests: `LIGHT.*` (`tests/unit/lighting.cpp`, CPU side), captures `tests/capture/lighting*.capture.json`.
