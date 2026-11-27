# src/renderer/shaders

GLSL shaders, compiled by the CMake build with `glslangValidator --target-env vulkan1.1` to
`resources/shaders/<file>.spv` in the build directory. Scene fragment shaders include `include/scene.glsl`, end with
`writeLit(unlit, sunlit, shade, position, alpha)` and are compiled twice: `<name>.frag.glsl.spv` and, with
`-DRAY_TRACING`, `<name>.frag.glsl.rt.spv` (picked by `sceneFragmentShader()`). Files named `*.rt.*.glsl` only exist
with ray tracing. `include/*.glsl` are not compiled on their own ([include](src-renderer-shaders-include.md)).
Several shaders are mirrored on the CPU for tests (noted below).

## Files

| File | Used by | What |
|---|---|---|
| `sky.vert.glsl`, `sky.frag.glsl` | `SkyPass` | one triangle at the far plane; sky colour (`skyColor`), sun and moon discs drawn slightly larger, stars at night |
| `terrain.vert.glsl` | `TerrainPass` | decodes the octahedral normal, passes position, normal, curve |
| `terrain.frag.glsl` | `TerrainPass` | the ground: earth, soil layers from the chunk's soil map read a few metres off (`soilWarp`), the higher texture wins, rock on the two vertical planes of steep faces, scree, relief looked up in baked rays (`reliefAt`, `reliefRays`, `soilLayer`), `slopeGrass`; darker and pushed under the grass |
| `grass.vert.glsl` | `GrassPass` | the shell at the top of the plants: height map per chunk (`GrassTopField`), lowered towards soil patches (soil map alpha) and on slopes (`slopeTall`), `v_cover` |
| `grass.frag.glsl` | `GrassPass` | looks the view ray up in the oblique (2D array, layer per azimuth of each elevation) and top rays of each species layer (`species()`, `hitPlant`, `obliqueRays`, `azimuthLayers`), closest hit, baked colour, blade shadows, slope cut, see-through on crests; mirrored by `lookupGrass` and `grassSpeciesAt` on the CPU |
| `grass_back.frag.glsl` | `GrassPass` | back faces of the shell: no colour, marks the stencil where they are in front of the ground |
| `vegetation.vert.glsl`, `vegetation.frag.glsl` | `VegetationPass` | SpeedTree geometry without wind; alpha test, normal map, baked occlusion, subsurface, two-sided leaves, tree shade |
| `vegetation_volume.vert.glsl`, `vegetation_volume.rt.frag.glsl` | `VegetationPass` (ray tracing) | a far plant's box (12 triangles, no vertex buffer); the view ray marched through the species' density volume, stops at a per-pixel threshold, lit as a leaf through its own crown |
| `animal.vert.glsl`, `animal.frag.glsl` | `AnimalPass` | skinning with four joints a vertex from the frame's joint buffer (set 2); lit as the vegetation |
| `animal_skin.rt.comp.glsl` | `AnimalPass` (ray tracing) | the same skinning, an invocation a vertex, into the buffer the animals' structures are built from (buffer device addresses) |
| `model.vert.glsl`, `model.frag.glsl` | `ModelPass` | glTF meshes: base colour texture times the material colour |
| `uirender.vert.glsl`, `uirender.frag.glsl` | `UIPass` | ImGui vertices (scale and translate push constants), font atlas |
| `marchingcubes.comp.glsl` | `TerrainSys` | one invocation per cube, triangles appended to the slot's vertex buffer through the indirect command's `vertexCount` (subgroup ops), `vertexNormal` (area weighted, the four cubes around an edge), `groundCurve`; mode 1 clamps overflows; mirrored by `MarchingCubes` and `ground_curve.h` |
| `fullscreen.vert.glsl` | `SunVisibility` | one triangle over the screen |
| `sun_visibility.rt.frag.glsl` | `SunVisibility` | rays from the point under the pixel (from the depth, lifted by `liftAlpha`) to points of the sun's or moon's disc within the traced range |
| `sun_resolve.frag.glsl` | `SunVisibility` | temporal blend of the visibility: reprojects from the depth and the previous view, rejects disocclusion, clamps to the neighbourhood |
| `composite.frag.glsl` | `SunVisibility` | colour + sun x visibility (smoothed over same-surface neighbours) into the target's image |
| `probe_update.rt.comp.glsl` | `ProbeVolume` | probes of a brick in modes first, trace, gather, fill, open: rays all around, sky on a miss, hit colour times the light there (shadow ray to the sun, torches), L1 per colour + sun and sky seen |
| `plant_bake.rt.comp.glsl` | `PlantVolumes` | an invocation a texel: short rays with the leaves' alpha test against the species placed alone (Bake mask): density, mean colour, normal, sky seen |

## Docs

Passes and stages that load them: [pass.sky](../systems/pass.sky.md), [pass.terrain](../systems/pass.terrain.md),
[pass.grass](../systems/pass.grass.md), [pass.vegetation](../systems/pass.vegetation.md),
[pass.animals](../systems/pass.animals.md), [pass.model](../systems/pass.model.md), [pass.ui](../systems/pass.ui.md),
[Terrain](../systems/Terrain.md), [renderer.sun_visibility](../systems/renderer.sun_visibility.md),
[renderer.probes](../systems/renderer.probes.md), [renderer.plant_volumes](../systems/renderer.plant_volumes.md).
