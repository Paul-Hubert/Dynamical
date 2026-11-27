# src/renderer/shaders/include

GLSL included by the scene and lighting shaders; not compiled on their own. They declare set 0 (the view set of
`Context::view_layout`) and the functions every scene shader shares.

## Files

| File | What |
|---|---|
| `view.glsl` | set 0 binding 0 `View` (`ViewUBO`) and binding 3 `Lights` (`LightsUBO`); `skyColor`, `skyRadiance` (mirror `logic/sky/sky.h`), `fogAmount`; the light that casts shadows |
| `scene.glsl` | what every scene fragment shader shares: the view and lights, the shade of the plants, the point lights; `writeLit` (without ray tracing the lit colour into the target's image; with `RAY_TRACING` colour and sun apart for `SunVisibility`, alpha = lift of the sun ray), `liftAlpha`, `terminatorLift`, `writeUnlit`; with ray tracing includes the rays of the torches and the probes |
| `tree_shade.glsl` | binding 1: `treeShade(position, above)` from the crown map of `TreeShade` with a noise for flecks of sun (`shadeHash`, `shadeNoise`); shadow offset no lower than `TreeShade::min_height` |
| `rays.glsl` | `RAY_TRACING` only (needs `GL_EXT_ray_query`, `GL_EXT_buffer_reference`, `GL_EXT_scalar_block_layout`, `GL_EXT_nonuniform_qualifier`): binding 4 TLAS, binding 5 geometry table (`RayGeometry` = `RayScene::GeometryEntry`), binding 6 leaf textures, bindings 10-12 plant volumes (density, colour, normal), masks (`RayScene::Mask`), `rayLeaf` (alpha test of a hit), `rayBox`, `volumeTexels` (far plants' volumes), `traceShadow` |
| `probes.glsl` | `RAY_TRACING` only, after `view.glsl`: bindings 7-9, `probeAt` (brick of a position through the wrapping table), `probeLight()` (ambient light and the sun's shadow beyond the traced range) |

## Docs

[renderer.lights](../systems/renderer.lights.md), [renderer.tree_shade](../systems/renderer.tree_shade.md),
[renderer.ray_scene](../systems/renderer.ray_scene.md), [renderer.probes](../systems/renderer.probes.md),
[renderer.sun_visibility](../systems/renderer.sun_visibility.md).
