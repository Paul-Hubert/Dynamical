# renderer.tree_shade

| | |
|---|---|
| Class | `dy::TreeShade` (`src/renderer/tree_shade.h`, `src/renderer/tree_shade.cpp`) |
| Registered | not a system: owned by `Renderer`, always there — scope Pass |
| Params | `RenderSettings::tree_shade` (strength, default 0.85; 0 no shade) |
| Runs | `update()` in `Renderer::render()` after `Lights::update`; registry signals whenever a `Plant` is constructed or destroyed |

## Purpose

The shade of the plants on the ground without shadow maps: each plant taller than 1.5 m draws the shadow of its crown
as two soft discs on a map of the world seen from above (one texel a metre, 2048 m wrapping), moved to where the light
(sun or moon) puts them. Set 0 binding 1 of the scene pipelines; `treeShade()` of `include/tree_shade.glsl` reads it
in the terrain, grass and vegetation shaders up to 700 m from the camera.

## Behaviour

- Constructor: repeat linear sampler (`Context::tree_shade_sampler`); light direction from `skyLight(Sky)` when there
  is a `Sky`, shadow slope = light.xz / max(light.y, 0.2); creates the `Transform` storage; splats every existing
  `Plant`; connects `on_construct<Plant>` and `on_destroy<Plant>`; uploads the first map.
- `onPlant`: needs `VegetationLibrary`, a `Transform` on the entity (at construction time) and a valid species. Height
  = species height x scale.y; under 1.5 m nothing. Crown radius = min(radius x scale, 0.6 height + 1), strength
  0.9 x clamp((height - 1.5) / 4, 0.15, 1). Two discs: at 0.5 and 0.8 of the height along the slope, radii 0.85 and
  0.6 of the crown; added to the optical depth with a quadratic falloff; their 64-texel tiles are marked dirty.
- `onPlantDestroyed`: subtracts the same discs.
- `update`: destroys retired images older than `NUM_FRAMES + 1` frames; `followLight`: when the light moved more than
  1 degree (10 degrees with ray tracing, where the map only seeds new probes) clears and redraws every shadow; if any
  tile is dirty `upload`: converts dirty tiles to R8 (255 = depth 4), creates a new 2048² image through the transfer
  queue, retires the previous one, writes `Context::tree_shade_view` (the targets rewrite binding 1 every frame).
- `treeShadeView(reg)`: (`RenderSettings::tree_shade`, 1/2048, 700) for `ViewUBO::tree_shade`.
- Plants are not expected to move: a `Transform` changed after construction is not followed.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Plant` | component | R | view, get, on_construct / on_destroy |
| `Transform` | component | R | try_get |
| `VegetationLibrary` | context | R | find |
| `Sky` | context | R | find |
| `RenderSettings` | context | R | find (`treeShadeView`) |

## Side effects

- A 4 MB image upload each frame the map changes (new plants, light moved); registry signal connections.

## Interactions

- `ForestSys`, `VegetationScatter` create plants (the signal splats them); `Sky` moves the light.
- Probes start from it (`probe_update.rt.comp.glsl`, `First` mode).

## Tests and scenes

`FOREST.*` (`tests/unit/forest.cpp`); scenes `forest`, `forest_walk`, `tautavel_walk`; capture `lighting.capture.json`.
