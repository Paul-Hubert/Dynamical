# src/renderer/passes

The scene passes. Each is a `ScenePass` (`../scene_pass.h`): it builds one pipeline per render target in `createPipeline` (the colour formats and attachment counts differ), does its CPU work once a frame in `update(frame_index)` on the main thread with the registry writable, and records its draws in `record(command, view)`, which runs **concurrently for the desktop and the headset** on two taskflow workers. `record()` only reads: every pass takes `const entt::registry& creg = reg` and uses `creg.view<const ...>`, `creg.ctx().find<...>()`; per-target lists are built in `update()`.

The scene's `renderer.passes` lists them by scene name; `Renderer` creates `SkyPass` first, then the listed ones in order (draw order). Scene passes draw in `SunVisibility`'s render pass with ray tracing (two colour outputs, `Context::sceneAttachments()`), else in the target's own render pass. Their fragment shaders end with `writeLit()` (`shaders/include/scene.glsl`) and exist in two builds, picked by `sceneFragmentShader()`.

## Files

| File | Scene name | What it draws |
|---|---|---|
| [`sky_pass.h`](../../../../../../src/renderer/passes/sky_pass.h), [`sky_pass.cpp`](../../../../../../src/renderer/passes/sky_pass.cpp) | (always first) | `SkyPass` "Sky": one fullscreen triangle at the far plane, no depth test (`sky.vert`, `sky.frag`) |
| [`terrain_pass.h`](../../../../../../src/renderer/passes/terrain_pass.h), [`terrain_pass.cpp`](../../../../../../src/renderer/passes/terrain_pass.cpp) | `terrain` | `TerrainPass` "Terrain": every `ChunkC` + `ChunkGPU` + `ChunkReady` chunk, `drawIndirect` from `TerrainBuffers`; ground textures of `resources/ground` (flat colours without), relief rays (`resources/ground_relief_<kind>.bin`, baked when missing or stale); `terrainVertexBindings()` / `Attributes()` shared with the grass |
| [`grass_pass.h`](../../../../../../src/renderer/passes/grass_pass.h), [`grass_pass.cpp`](../../../../../../src/renderer/passes/grass_pass.cpp) | `grass` | `GrassPass` "Grass": the same chunks again as the grass shell; baked rays of the ten kinds (`resources/grass_raycast_<kind>.bin`), noise and species textures, and the per-chunk height map of the plant tops (`GrassTopField`, a layer per chunk through `ChunkLayers`); with a stencil, back faces mark it, fronts drawn whole and cut (see-through over crests) |
| [`model_pass.h`](../../../../../../src/renderer/passes/model_pass.h), [`model_pass.cpp`](../../../../../../src/renderer/passes/model_pass.cpp) | `model` | `ModelPass` "Models": every `Transform` + `ModelRenderable`, indexed draws of its `ModelC` parts, one material set per material; gives each model mesh to `RayMeshes` |
| [`vegetation_pass.h`](../../../../../../src/renderer/passes/vegetation_pass.h), [`vegetation_pass.cpp`](../../../../../../src/renderer/passes/vegetation_pass.cpp) | `vegetation` | `VegetationPass` "Vegetation": every `Transform` + `Plant`; species loaded on first use (taskflow), a level of detail per plant and target, desktop cone culling, two-sided leaves, billboards; with ray tracing far plants as boxes drawn from `PlantVolumeSet` (`vegetation_volume.*`) and the most detailed level given to the rays |
| [`animal_pass.h`](../../../../../../src/renderer/passes/animal_pass.h), [`animal_pass.cpp`](../../../../../../src/renderer/passes/animal_pass.cpp) | `animals` | `AnimalPass` "Animals": every `Transform` + `Animal` + `AnimalPose`, skinned with the frame's joint buffer (set 2); with ray tracing skins the nearest casters in compute and lists them in `RayAnimals` |
| [`ui_pass.h`](../../../../../../src/renderer/passes/ui_pass.h), [`ui_pass.cpp`](../../../../../../src/renderer/passes/ui_pass.cpp) | `ui` | `UIPass` "UI": Dear ImGui draw data; desktop only (`supports`), overlay (after the composite) |

## Access per pass

`update()` runs on the main thread; `record()` runs concurrently with a const registry. Constructor accesses happen when the `Renderer` is built, before any system's `preinit`.

| Pass | Constructor | `update()` | `record()` |
|---|---|---|---|
| SkyPass | | | nothing from the registry |
| TerrainPass | `RenderSettings` (anisotropy), `tf::Executor` | (none) | `RenderSettings`, `TerrainBuffers`, `SoilLayers`, `Settings::ground_relief`; view `ChunkC`, `ChunkGPU`, `ChunkReady` |
| GrassPass | writes `RenderSettings::grass_pass = true`; `RenderSettings` (anisotropy), `Settings::grass_kind` | `RenderSettings::grass_params`, `TerrainBuffers`; view `ChunkGPU` + `ChunkReady`, `ChunkC` (bakes height maps: `Transfer::updateImage`) | `RenderSettings`, `TerrainBuffers`, `SoilLayers`; view `ChunkC`, `ChunkGPU`, `ChunkReady` |
| ModelPass | storages of `ModelC`, `ModelRenderable`, `Transform` | `ModelC` readwrite (material sets, `ray_mesh`), `RayMeshes::add` | `RenderSettings::models`; view `Transform` + `ModelRenderable`, `try_get<ModelC>` |
| VegetationPass | storages of `Plant`, `Transform`; creates `VegetationStats`, `RayPlantMeshes` (ray tracing); `vegetationLibrary()` (creates `VegetationLibrary` if absent) | `VegetationStats` reset and filled; `VegetationPreload`, `PlantVolumeSet`, `RenderSettings`, `Camera`, `VRInput`, `VRRig`; view `Transform` + `Plant`; finished loads write `RayMeshes`, `RayPlantMeshes` | `RenderSettings` (normal maps, subsurface), `PlantVolumeSet`; the lists built in `update()` |
| AnimalPass | storages of `Animal`, `AnimalPose`, `Transform`; creates `AnimalStats`, `RayAnimals` (ray tracing); `animalLibrary()` | `AnimalStats` reset and filled; `RenderSettings`, `Camera`, `VRInput`, `VRRig`; view `Transform` + `Animal` + `AnimalPose` (joints copied); `RayAnimals` rewritten | `RenderSettings` (normal maps); the lists built in `update()` |
| UIPass | (none) | `ImGui::Render()`, copies the draw lists | nothing from the registry |

Exact notes per type are in [`_data/renderer.json`](../../../../_data/renderer.json) (`consumers`).

## Descriptor sets of the passes

| Pass | Set 0 | Set 1 | Set 2 | Push constants |
|---|---|---|---|---|
| Sky | view | | | |
| Terrain | view | 5 samplers: legacy grass / rock array, ground colour, ground detail, relief rays, relief top rays | | `TerrainPC` (fragment): chunk origin + soil layer per draw, tiles, smoothness, under-grass, scree, relief depths |
| Grass | view | 11 samplers: baked rays (height, normal, id, colour; oblique and top), noise, height maps (vertex), species noises | | `GrassPC` (vertex + fragment): chunk origin + height and soil layers per draw, grass parameters |
| Models | view | material texture | | model matrix, colour |
| Vegetation | view | colour, normal, extra, subsurface | | model matrix, tint, params; volumes: `VolumePC` with set 0 only |
| Animals | view | colour, normal | joint matrices of the frame (storage buffer) | model matrix, tint, params (first joint) |
| UI | font atlas | | | scale and translate |

## Around it

Parent: [src/renderer](../README.md). Shaders: [shaders](../shaders/README.md). Per-chunk maps: [terrain](../terrain/README.md). Ray tracing hand-offs (`RayMeshes`, `RayPlantMeshes`, `RayAnimals`, `PlantVolumeSet`): [lighting](../lighting/README.md). Docs: [ground](../../../../../ground.md), [ground relief](../../../../../ground-relief.md), [grass](../../../../../grass.md), [vegetation](../../../../../vegetation.md), [animals](../../../../../animals.md), [lighting](../../../../../lighting.md).
