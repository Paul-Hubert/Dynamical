# src/renderer/shaders/include

GLSL headers included by the shaders of [shaders](../README.md); not compiled on their own (CMake only tracks them as dependencies).

| Header | Content | Included by |
|---|---|---|
| [`view.glsl`](../../../../../../../src/renderer/shaders/include/view.glsl) | set 0 binding 0 (`View`: the `ViewUBO` of `renderer/view_ubo.h`) and binding 3 (`Lights`: `LightsUBO` of `lighting/lights.h`); `skyColor`, `skyRadiance` mirroring `logic/sky/sky.h` | `scene.glsl`, `sky.vert`, `composite.frag`, `sun_resolve.frag`, `sun_visibility.rt.frag`, `probe_update.rt.comp`, `plant_bake.rt.comp` |
| [`scene.glsl`](../../../../../../../src/renderer/shaders/include/scene.glsl) | what every scene fragment shader shares: view, lights, tree shade, point lights, `writeLit(unlit, sunlit, shade, position, alpha)`; with `RAY_TRACING` the rays of the torches and the probes | `sky.frag`, `terrain.frag`, `grass.frag`, `model.frag`, `vegetation.frag`, `animal.frag`, `vegetation_volume.rt.frag` (each but the last also gets a `.rt.spv` build) |
| [`tree_shade.glsl`](../../../../../../../src/renderer/shaders/include/tree_shade.glsl) | `treeShade()`: the crown shadows map, set 0 binding 1 | `scene.glsl`, `probe_update.rt.comp` |
| [`rays.glsl`](../../../../../../../src/renderer/shaders/include/rays.glsl) | ray queries against the scene: set 0 bindings 4 to 6 and 10 to 12, `RayGeometry` (the geometry table of `RayScene`), alpha-tested hits, `traceShadow` | `scene.glsl` (its `RAY_TRACING` build), `sun_visibility.rt.frag`, `probe_update.rt.comp`, `plant_bake.rt.comp` |
| [`probes.glsl`](../../../../../../../src/renderer/shaders/include/probes.glsl) | reading the irradiance probes: set 0 bindings 7 to 9, `probeLight()` | `scene.glsl` (its `RAY_TRACING` build), `sun_visibility.rt.frag`, `probe_update.rt.comp` |

Set 0 layout and who fills each binding: [src/renderer](../../README.md#descriptor-set-conventions).
