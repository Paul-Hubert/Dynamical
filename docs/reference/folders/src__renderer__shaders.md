---
title: "src/renderer/shaders"
kind: folder
generated: tools/gen_reference.py
---
# `src/renderer/shaders/`

GLSL sources of every pipeline, compiled to SPIR-V by CMake with glslangValidator --target-env vulkan1.1 into resources/shaders/<name>.spv. Scene fragment shaders are compiled twice (plain and `.rt.spv` with -DRAY_TRACING); `*.rt.*.glsl` exist only with ray tracing.

## How it fits together

Scene fragment shaders (`sky`, `terrain`, `grass`, `model`, `vegetation`, `animal`) include `include/scene.glsl` and end with `writeLit(unlit, sunlit, shade, position, alpha)`; the pass picks the variant with `sceneFragmentShader(ctx, name)` (src/renderer/util/pipeline.cpp:71). With ray tracing they write two attachments (colour, sun) that `SunVisibility` traces and composites. Set 0 is the view set of every scene pipeline (ViewUBO binding 0, tree shade 1, soil maps 2, lights 3, TLAS 4, geometry table 5, ray textures 6, probes 7-9, plant volumes 10-12). Compute shaders: `marchingcubes.comp.glsl` (Terrain system), and with ray tracing `probe_update`, `plant_bake`, `animal_skin`. CPU mirrors: `lookupGrass` (grass.frag), `MarchingCubes::vertexNormal` / `groundCurve` (marchingcubes), `skyLight` (view.glsl sky), `grassSpeciesAt` (species()).

## Files

| File | Role |
|---|---|
| [`animal.frag.glsl`](../../../src/renderer/shaders/animal.frag.glsl) | pass:animals fragment shader (and .rt.spv with RAY_TRACING): albedo with alpha test, tangent-space normal map, lit through writeLit (sun, sky/probes, tree shade, torches) |
| [`animal.vert.glsl`](../../../src/renderer/shaders/animal.vert.glsl) | pass:animals vertex shader: four-joint linear skinning from the storage buffer of joint matrices (set 2), height above the feet |
| [`animal_skin.rt.comp.glsl`](../../../src/renderer/shaders/animal_skin.rt.comp.glsl) | AnimalPass compute (ray tracing only): skins the shadow level of a caster into the shared buffer RayScene builds/refits its structure from (one invocation a vertex) |
| [`composite.frag.glsl`](../../../src/renderer/shaders/composite.frag.glsl) | SunVisibility composite pass: colour + sun x visibility into the target's image, visibility smoothed over same-surface neighbours |
| [`fullscreen.vert.glsl`](../../../src/renderer/shaders/fullscreen.vert.glsl) | full-screen triangle vertex shader of the SunVisibility trace, resolve and composite pipelines |
| [`grass.frag.glsl`](../../../src/renderer/shaders/grass.frag.glsl) | pass:grass fragment shader: looks the view ray up in the baked oblique/top ray textures of up to 4 species layers (kinds by the species noise), blade colour/normal/id of the closest hit, slope and soil cut-offs, see-through on crests, lighting |
| [`grass.vert.glsl`](../../../src/renderer/shaders/grass.vert.glsl) | pass:grass vertex shader: lifts each terrain vertex to the top of the plants (per-chunk height map, set 1 binding 3), lowers the shell on slopes and near soil patches, gives v_cover and the curve |
| [`grass_back.frag.glsl`](../../../src/renderer/shaders/grass_back.frag.glsl) | pass:grass `backs` pipeline: marks in the stencil where the back of the shell is in front of the ground (no colour) |
| [`marchingcubes.comp.glsl`](../../../src/renderer/shaders/marchingcubes.comp.glsl) | `Terrain` system compute: marching cubes of one chunk, appends TerrainVertex triangles and the indirect vertex count, area-weighted vertex normals and ground curvature |
| [`model.frag.glsl`](../../../src/renderer/shaders/model.frag.glsl) | pass:model fragment shader: base colour texture x factor x tint, lit through writeLit |
| [`model.vert.glsl`](../../../src/renderer/shaders/model.vert.glsl) | pass:model vertex shader: model matrix from push constants |
| [`plant_bake.rt.comp.glsl`](../../../src/renderer/shaders/plant_bake.rt.comp.glsl) | PlantVolumes compute (ray tracing only): bakes density, colour and normal + sky visibility of a species volume against its lone instance (RayBake) |
| [`probe_update.rt.comp.glsl`](../../../src/renderer/shaders/probe_update.rt.comp.glsl) | ProbeVolume compute (ray tracing only): first look, trace + gather (L1 light per colour, sun and sky seen), fill and open modes of the irradiance probes |
| [`sky.frag.glsl`](../../../src/renderer/shaders/sky.frag.glsl) | pass:sky fragment shader: skyColor, sun and moon discs, stars |
| [`sky.vert.glsl`](../../../src/renderer/shaders/sky.vert.glsl) | pass:sky vertex shader: full-screen triangle at the far plane with the view direction |
| [`sun_resolve.frag.glsl`](../../../src/renderer/shaders/sun_resolve.frag.glsl) | SunVisibility temporal resolve: blends this frame's sun rays with the reprojected history, rejection and neighbourhood clamping |
| [`sun_visibility.rt.frag.glsl`](../../../src/renderer/shaders/sun_visibility.rt.frag.glsl) | SunVisibility trace pass (ray tracing only): one or two rays per pixel to the sun/moon disc within the traced range (probes beyond) |
| [`terrain.frag.glsl`](../../../src/renderer/shaders/terrain.frag.glsl) | pass:terrain fragment shader: earth, soil patches (mud/stones/sand by height), relief lookup (reliefAt), rock triplanar on steep faces, scree, darkening under the grass |
| [`terrain.vert.glsl`](../../../src/renderer/shaders/terrain.vert.glsl) | pass:terrain vertex shader: decodes the octahedral normal of TerrainVertex |
| [`uirender.frag.glsl`](../../../src/renderer/shaders/uirender.frag.glsl) | pass:ui fragment shader: vertex colour x font/texture |
| [`uirender.vert.glsl`](../../../src/renderer/shaders/uirender.vert.glsl) | pass:ui vertex shader: ImGui 2D positions scaled/translated by push constants |
| [`vegetation.frag.glsl`](../../../src/renderer/shaders/vegetation.frag.glsl) | pass:vegetation fragment shader: SpeedTree maps (colour/alpha, normal, extra, subsurface), two-sided leaves, baked occlusion, tree shade, billboard fade |
| [`vegetation.vert.glsl`](../../../src/renderer/shaders/vegetation.vert.glsl) | pass:vegetation vertex shader: SpeedTree vertices (no wind), tangent frame, occlusion and billboard fade |
| [`vegetation_volume.rt.frag.glsl`](../../../src/renderer/shaders/vegetation_volume.rt.frag.glsl) | pass:vegetation volume pipeline (ray tracing only): ray-marches a far plant through its species volume, lit like a leaf |
| [`vegetation_volume.vert.glsl`](../../../src/renderer/shaders/vegetation_volume.vert.glsl) | pass:vegetation volume pipeline: the box of a far plant, 36 vertices without a buffer |

## Subfolders

- [`include/`](src__renderer__shaders__include.md): GLSL headers shared by the scene and lighting shaders; never compiled on their own.

## Systems implemented here

- [Terrain](../systems/Terrain.md): Meshes chunk densities on the GPU with the marching cubes compute shader, owns the per-chunk vertex buffers and indirect draws, and destroys unloaded chunk entities.

