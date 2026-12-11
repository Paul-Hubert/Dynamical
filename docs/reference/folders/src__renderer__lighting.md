---
title: "src/renderer/lighting"
kind: folder
generated: tools/gen_reference.py
---
# `src/renderer/lighting/`

The lighting on the GPU: the per-frame lights UBO, and with ray tracing the ray scene (acceleration structures), the irradiance probes, the baked plant volumes and the per-pixel sun visibility.

## How it fits together

`Lights` (always) fills set 0 binding 3 from `Sky` and `PointLight`s. With ray tracing `Renderer` also makes `RayScene`, `ProbeVolume` and `PlantVolumes`, and each target a `SunVisibility`. Per frame in `Renderer::render`: passes add meshes (`RayMeshes`, `RayPlantMeshes`, `RayAnimals` in ray_meshes.h) in their update -> `PlantVolumes::prepare` (requests `RayBake`) -> `RayScene::update` (bottom levels for chunks with `ChunkTriangles`, meshes, animals; top level with chunks, plants (`PlantInRays`, `PlantRayTransforms`), animals, bake mesh, models) -> `ProbeVolume::update` (bricks for `ChunkLit` chunks, ray budget) -> `PlantVolumes::update` (bake slices, then `PlantVolumeSet`). `LightingStats` (logic/components) reports progress for the debug menu and captures. Recording: SunVisibility traces sun rays per pixel and composites.

## Files

| File | Role |
|---|---|
| [`lights.cpp`](../../../src/renderer/lighting/lights.cpp) | Lights: LightsUBO from Sky (skyLight), open-sky probe light, 8 nearest point lights; lightingView() |
| [`lights.h`](../../../src/renderer/lighting/lights.h) | LightsUBO layout (set 0 binding 3) and Lights declaration |
| [`plant_volumes.cpp`](../../../src/renderer/lighting/plant_volumes.cpp) | PlantVolumes: per-species 3D volume bake (density, colour, normal) a few slices a frame, mips, RayBox and PlantVolumeSet |
| [`plant_volumes.h`](../../../src/renderer/lighting/plant_volumes.h) | PlantVolumes declaration and limits |
| [`probe_volume.cpp`](../../../src/renderer/lighting/probe_volume.cpp) | ProbeVolume: brick allocation per lit chunk, probe classes upload, scheduled trace/gather/fill/open dispatches within the ray budget |
| [`probe_volume.h`](../../../src/renderer/lighting/probe_volume.h) | ProbeVolume declaration |
| [`ray_meshes.h`](../../../src/renderer/lighting/ray_meshes.h) | RayMesh, RayBox and the context variables RayMeshes, RayBake, RayPlantMeshes, PlantVolumeSet, RayAnimals; tags/components PlantInRays, PlantRayTransforms |
| [`ray_scene.cpp`](../../../src/renderer/lighting/ray_scene.cpp) | RayScene: builds/refits bottom levels, geometry table, instance gathering and per-frame top level build |
| [`ray_scene.h`](../../../src/renderer/lighting/ray_scene.h) | RayScene declaration, Accel, ChunkLit tag, instance masks |
| [`sun_visibility.cpp`](../../../src/renderer/lighting/sun_visibility.cpp) | SunVisibility: scene images per eye, trace/resolve/composite pipelines and recording |
| [`sun_visibility.h`](../../../src/renderer/lighting/sun_visibility.h) | SunVisibility declaration |

## Systems implemented here

- [renderer:Lights](../systems/renderer_Lights.md): Fills the LightsUBO of the frame (set 0 binding 3): the sun or moon, sky colours, ambient light, the open-sky probe light and the 8 point lights nearest to a viewer.
- [renderer:PlantVolumes](../systems/renderer_PlantVolumes.md): With ray tracing only: bakes, a few slices a frame, three 3D textures (density, colour, normal + sky) per plant species against its own acceleration structure; far plants are then boxes in the rays and drawn from the volume.
- [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md): With ray tracing only: a brick of 65³ irradiance probes per lit chunk (pages of 8 bricks, 8 pages), traced in the compute commands within a ray budget a frame; the ambient light of every scene shader.
- [renderer:RayScene](../systems/renderer_RayScene.md): With ray tracing only: builds the bottom-level acceleration structures (chunks, pass meshes, animals, the unit box of far plants) and every frame the top-level structure and geometry table the shaders trace.
- [renderer:SunVisibility](../systems/renderer_SunVisibility.md): With ray tracing, one per target: the images the scene passes draw in (colour, sun, depth), the per-pixel sun rays filtered over time, and the composite into the image the target shows. Does not touch the registry.

## Components and context types defined here

- [`ChunkLit`](../components/ChunkLit.md) (tag): Tag (ray tracing): the chunk's acceleration structure is in the scene the rays see, or the chunk has no triangle.
- [`PlantInRays`](../components/PlantInRays.md) (tag): Tag (ray tracing): the plant is its leaves in the rays (within the tier's plant geometry range of a viewer, left at 1.15x).
- [`PlantRayTransforms`](../components/PlantRayTransforms.md) (component): Cached top-level instance transforms of a plant (its mesh, and its species box over its bounds); plants do not move.
- [`PlantVolumeSet`](../components/PlantVolumeSet.md) (context): Context variable (ray tracing): the baked volume of each vegetation species, for the pass that draws far plants from it.
- [`RayAnimals`](../components/RayAnimals.md) (context): Context variable (ray tracing): the animals casting shadows this frame, their skinned positions in a GPU buffer.
- [`RayBake`](../components/RayBake.md) (context): Context variable (ray tracing): a mesh to put alone in this frame's top level, seen only by bake rays (PlantVolumes asks, RayScene answers).
- [`RayMeshes`](../components/RayMeshes.md) (context): Context variable (ray tracing): the meshes, plant volume boxes and alpha textures the passes give to the rays; ids are stable, nothing is removed.
- [`RayPlantMeshes`](../components/RayPlantMeshes.md) (context): Context variable (ray tracing): per vegetation species, its ray mesh, its volume box and its bounds.

