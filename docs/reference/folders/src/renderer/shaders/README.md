# src/renderer/shaders

GLSL sources of the renderer, compiled to SPIR-V by CMake with `glslangValidator` into `build/resources/shaders/<file>.spv` (`--target-env vulkan1.1`). Files named `*.rt.*.glsl` are compiled with `--target-env vulkan1.2 -DRAY_TRACING` and only loaded where the device has ray queries. Fragment shaders that include `include/scene.glsl` are compiled a second time with the rays, as `<file>.rt.spv`; `sceneFragmentShader()` (`util/pipeline.h`) picks the build. The headers in [include](include/README.md) are not compiled on their own.

## Files

| Shader | Used by | What it does |
|---|---|---|
| [`marchingcubes.comp.glsl`](../../../../../../src/renderer/shaders/marchingcubes.comp.glsl) | `TerrainSys` ([Terrain](../../../../systems/Terrain.md)) | marching cubes of one chunk, one invocation per cube; appends triangles, counts vertices in the indirect command; mode 1 clamps an overflow |
| [`sky.vert.glsl`](../../../../../../src/renderer/shaders/sky.vert.glsl) | `SkyPass` | one triangle over the screen at the far plane |
| [`sky.frag.glsl`](../../../../../../src/renderer/shaders/sky.frag.glsl) | `SkyPass` (scene shader, two builds) | sky colour, sun and moon discs, stars |
| [`terrain.vert.glsl`](../../../../../../src/renderer/shaders/terrain.vert.glsl) | `TerrainPass` | `TerrainVertex` in, octahedral normal decoded |
| [`terrain.frag.glsl`](../../../../../../src/renderer/shaders/terrain.frag.glsl) | `TerrainPass` (scene shader, two builds) | earth, soil patches by height, relief lookup, rock on steep faces, scree, darkened under grass |
| [`grass.vert.glsl`](../../../../../../src/renderer/shaders/grass.vert.glsl) | `GrassPass` | the shell at the top of the grass from the chunk vertices and the height map of the chunk |
| [`grass.frag.glsl`](../../../../../../src/renderer/shaders/grass.frag.glsl) | `GrassPass` (scene shader, two builds) | view ray looked up in the baked rays of up to four layers of plant kinds |
| [`grass_back.frag.glsl`](../../../../../../src/renderer/shaders/grass_back.frag.glsl) | `GrassPass` (back faces, with a stencil) | marks the stencil where the back of the shell is in front of the ground; no colour |
| [`model.vert.glsl`](../../../../../../src/renderer/shaders/model.vert.glsl) | `ModelPass` | `ModelVertex` by the model matrix |
| [`model.frag.glsl`](../../../../../../src/renderer/shaders/model.frag.glsl) | `ModelPass` (scene shader, two builds) | base colour texture times factor and tint |
| [`vegetation.vert.glsl`](../../../../../../src/renderer/shaders/vegetation.vert.glsl) | `VegetationPass` | SpeedTree geometry, no wind |
| [`vegetation.frag.glsl`](../../../../../../src/renderer/shaders/vegetation.frag.glsl) | `VegetationPass` (scene shader, two builds) | alpha test, normal map, occlusion, subsurface, tree shade |
| [`vegetation_volume.vert.glsl`](../../../../../../src/renderer/shaders/vegetation_volume.vert.glsl) | `VegetationPass` (ray tracing) | the box of a far plant, 36 vertices without a buffer |
| [`vegetation_volume.rt.frag.glsl`](../../../../../../src/renderer/shaders/vegetation_volume.rt.frag.glsl) | `VegetationPass` (ray tracing) | the far plant drawn from its species' baked volume (PlantVolumeSet) |
| [`animal.vert.glsl`](../../../../../../src/renderer/shaders/animal.vert.glsl) | `AnimalPass` | skinning with four joints a vertex from the frame's joint buffer |
| [`animal.frag.glsl`](../../../../../../src/renderer/shaders/animal.frag.glsl) | `AnimalPass` (scene shader, two builds) | colour, alpha test, normal map, tree shade |
| [`animal_skin.rt.comp.glsl`](../../../../../../src/renderer/shaders/animal_skin.rt.comp.glsl) | `AnimalPass` (ray tracing, compute) | skins the shadow level of an animal into the buffer its acceleration structure is built from |
| [`uirender.vert.glsl`](../../../../../../src/renderer/shaders/uirender.vert.glsl), [`uirender.frag.glsl`](../../../../../../src/renderer/shaders/uirender.frag.glsl) | `UIPass` | Dear ImGui vertices and font atlas |
| [`fullscreen.vert.glsl`](../../../../../../src/renderer/shaders/fullscreen.vert.glsl) | `SunVisibility` | one triangle over the screen |
| [`sun_visibility.rt.frag.glsl`](../../../../../../src/renderer/shaders/sun_visibility.rt.frag.glsl) | `SunVisibility::trace` | rays from the pixel's point to the sun's disc within the traced range |
| [`sun_resolve.frag.glsl`](../../../../../../src/renderer/shaders/sun_resolve.frag.glsl) | `SunVisibility::trace` | blends this frame's rays with the reprojected history |
| [`composite.frag.glsl`](../../../../../../src/renderer/shaders/composite.frag.glsl) | `SunVisibility::composite` | colour + sun x visibility into the image the target shows |
| [`probe_update.rt.comp.glsl`](../../../../../../src/renderer/shaders/probe_update.rt.comp.glsl) | `ProbeVolume` | first, trace, gather, fill and open-air updates of the probes of a brick |
| [`plant_bake.rt.comp.glsl`](../../../../../../src/renderer/shaders/plant_bake.rt.comp.glsl) | `PlantVolumes` | bakes slices of a species' density, colour and normal volumes against its own structure |

## Around it

Parent: [src/renderer](../README.md). Shared headers: [include](include/README.md). The passes that load them: [passes](../passes/README.md), [lighting](../lighting/README.md), [terrain](../terrain/README.md). Docs: [lighting](../../../../../lighting.md), [grass](../../../../../grass.md), [ground](../../../../../ground.md).
