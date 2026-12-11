---
title: "src/renderer/passes"
kind: folder
generated: tools/gen_reference.py
---
# `src/renderer/passes/`

The ScenePass implementations listed in a scene's `renderer.passes` (terrain, grass, vegetation, animals, model, ui) plus the sky pass every renderer draws first.

## How it fits together

Each pass builds a pipeline per render target (`createPipeline`), does its CPU work on the main thread in `update()` (may write the registry: loading jobs, stats, ray meshes, height maps) and records in `record()` concurrently for both targets reading only (`const entt::registry&`). Draw order is the scene's list after Sky; `UIPass` is an overlay (desktop only, after the sun composite). The terrain and grass passes draw the chunk meshes of TerrainBuffers by indirect draws; vegetation and animals load species on taskflow on first use.

## Files

| File | Role |
|---|---|
| [`animal_pass.cpp`](../../../src/renderer/passes/animal_pass.cpp) | pass:animals: skinned animal library meshes, joint buffer per frame, LODs, shadow casters skinned for the rays (RayAnimals) |
| [`animal_pass.h`](../../../src/renderer/passes/animal_pass.h) | AnimalPass declaration |
| [`grass_pass.cpp`](../../../src/renderer/passes/grass_pass.cpp) | pass:grass: baked grass rays of ten kinds (load/bake .bin), species and noise textures, per-chunk height maps, shell drawn up to three times with the stencil |
| [`grass_pass.h`](../../../src/renderer/passes/grass_pass.h) | GrassPass declaration |
| [`model_pass.cpp`](../../../src/renderer/passes/model_pass.cpp) | pass:model: glTF instances (ModelRenderable), material sets and ray meshes of ModelC |
| [`model_pass.h`](../../../src/renderer/passes/model_pass.h) | ModelPass declaration |
| [`sky_pass.cpp`](../../../src/renderer/passes/sky_pass.cpp) | pass:sky: full-screen sky triangle, always first |
| [`sky_pass.h`](../../../src/renderer/passes/sky_pass.h) | SkyPass declaration |
| [`terrain_pass.cpp`](../../../src/renderer/passes/terrain_pass.cpp) | pass:terrain: ground textures (ground.json), relief bake/load, indirect draw of every ready chunk with its soil layer; terrainVertexBindings/Attributes |
| [`terrain_pass.h`](../../../src/renderer/passes/terrain_pass.h) | TerrainPass declaration, TerrainVertex input description |
| [`ui_pass.cpp`](../../../src/renderer/passes/ui_pass.cpp) | pass:ui: ImGui::Render and draw lists, desktop overlay |
| [`ui_pass.h`](../../../src/renderer/passes/ui_pass.h) | UIPass declaration |
| [`vegetation_pass.cpp`](../../../src/renderer/passes/vegetation_pass.cpp) | pass:vegetation: SpeedTree species loading on taskflow, LOD per plant and target, culling, far plants from volumes, ray meshes of species |
| [`vegetation_pass.h`](../../../src/renderer/passes/vegetation_pass.h) | VegetationPass declaration |

## Systems implemented here

- [pass:animals](../systems/pass_animals.md): Draws every Transform + Animal + AnimalPose entity as a skinned mesh of the animal library (joint matrices in one storage buffer a frame), and with ray tracing skins the nearest animals for the shadow rays (RayAnimals).
- [pass:grass](../systems/pass_grass.md): Grass without blade geometry: redraws every chunk mesh as a shell at the top of the plants and looks each view ray up in rays baked against tiles of ten plant kinds (grass.frag.glsl).
- [pass:model](../systems/pass_model.md): Draws every Transform + ModelRenderable entity with the glTF mesh (ModelC) of the entity it points to; gives each new model its material sets and, with ray tracing, a RayMesh.
- [pass:sky](../systems/pass_sky.md): Draws the sky (sky colour, sun and moon discs, stars) behind everything as one full-screen triangle; created by every renderer, scenes do not list it.
- [pass:terrain](../systems/pass_terrain.md): Draws every meshed marching-cubes chunk with its indirect draw: earth, soil patches (mud, stones, sand) with their relief, rock on steep faces (terrain.frag.glsl).
- [pass:ui](../systems/pass_ui.md): Renders the Dear ImGui draw data on the desktop window, as an overlay after the scene (and after the sun composite with ray tracing).
- [pass:vegetation](../systems/pass_vegetation.md): Draws every Transform + Plant entity with the SpeedTree geometry of its species (loaded on first use on taskflow), one level of detail per plant and target, and with ray tracing far plants from their baked volume.

