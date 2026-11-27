# src/renderer/lighting

The GPU side of the lighting (docs/lighting.md): the lights of the frame for every target, and, only where the device
has ray queries, the scene the rays see, the sun's visibility per pixel, the irradiance probes and the baked volumes of
the plants. The CPU models they mirror are in `src/logic/sky/` and `src/logic/lighting/`.

## Files

| File | What |
|---|---|
| `lights.h`, `lights.cpp` | `LightsUBO` (binding 3), `Lights` (sun / moon, sky, open-sky probe light, 8 nearest point lights), `lightingView` |
| `ray_meshes.h` | shared types and context variables of the rays: `RayMesh`, `RayBox`, `RayMeshes`, `RayBake`, `RayPlantMeshes`, `PlantVolumeSet`, `RayAnimals`, `PlantInRays`, `PlantRayTransforms` |
| `ray_scene.h`, `ray_scene.cpp` | `RayScene`: bottom level structures per chunk, mesh, animal, the unit box; geometry table; top level structure every frame; `Accel`, `ChunkLit` |
| `sun_visibility.h`, `sun_visibility.cpp` | `SunVisibility`: per target the scene render pass (colour, sun, depth), sun rays, temporal resolve, composite |
| `probe_volume.h`, `probe_volume.cpp` | `ProbeVolume`: bricks of 65³ probes per lit chunk in pages, ray budget a frame, schedule, torches |
| `plant_volumes.h`, `plant_volumes.cpp` | `PlantVolumes`: per species density, colour and normal 3D textures baked against its structure, a few slices a frame |

## Main types and entry points

- `Lights::update(frame, time)`; `RayScene::update()`; `ProbeVolume::update(time)`, `viewSet()`;
  `PlantVolumes::prepare()`, `update(view_set)`; `SunVisibility::beginFrame/beginScene/endScene/trace/composite`.

## Components and context variables defined here

`ChunkLit` (tag), `RayMeshes`, `RayBake`, `RayPlantMeshes`, `PlantVolumeSet`, `RayAnimals` (context), `PlantInRays`
(tag), `PlantRayTransforms` (component).

## Docs

[renderer.lights](../systems/renderer.lights.md), [renderer.ray_scene](../systems/renderer.ray_scene.md),
[renderer.sun_visibility](../systems/renderer.sun_visibility.md), [renderer.probes](../systems/renderer.probes.md),
[renderer.plant_volumes](../systems/renderer.plant_volumes.md)
