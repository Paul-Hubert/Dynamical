---
title: "renderer:TreeShade"
kind: renderer
generated: tools/gen_reference.py
class: "TreeShade"
scope: ""
---
# renderer:TreeShade

Splats the crown shadows of every Plant taller than 1.5 m as two soft discs on a 2048 m wrapping map seen from above (set 0 binding 1), following Plant signals and the sun direction.

| | |
|---|---|
| Kind | renderer |
| Class | `TreeShade` |
| Needs renderer | yes |
| Sources | [`src/renderer/tree_shade.h:27`](../../../src/renderer/tree_shade.h#L27), [`src/renderer/tree_shade.cpp:16`](../../../src/renderer/tree_shade.cpp#L16), [`src/renderer/tree_shade.cpp:35`](../../../src/renderer/tree_shade.cpp#L35), [`src/renderer/tree_shade.cpp:153`](../../../src/renderer/tree_shade.cpp#L153) |

## Functionality

**Construction** (src/renderer/tree_shade.cpp:16): repeat sampler (published in `ctx.tree_shade_sampler`), initial light direction from `skyLight(Sky)` when there is one, then every existing `Plant` goes through `onPlant`, and `on_construct<Plant>` / `on_destroy<Plant>` are connected; the first image is uploaded.

**onPlant** (line 35): needs `VegetationLibrary`, the entity's `Transform` and its `Plant`; tall = species height x scale.y, ignored under 1.5 m; crown radius = min(species radius x scale, 0.6 tall + 1); strength 0.9 x clamp((tall-1.5)/4, 0.15, 1). Two discs are drawn where the light puts the middle (0.5 tall, radius 0.85 crown) and the top (0.8 tall, radius 0.6 crown) of the crown: centre = root - slope x height, slope = light.xz / max(light.y, 0.2). Each disc adds optical depth `strength x (1 - r^2/R^2)` to a float map of 2048² texels (1 m each, wrapping) and marks 64² tiles dirty. `onPlantDestroyed` subtracts the same discs.

**update()** (line 153, main thread): destroys image views retired more than NUM_FRAMES + 1 frames ago; `followLight` redraws every shadow when the `Sky` light moved more than 1 degree (10 degrees with ray tracing, where the map only seeds new probes); when anything is dirty converts the dirty tiles to R8 (depth x 255/4) and uploads a whole new image (the previous one is retired), setting `ctx.tree_shade_view`.

`treeShadeView(reg)` (line 171) gives `ViewUBO::tree_shade`: `RenderSettings::tree_shade` strength, 1/2048, reach 700 m.

## Lifecycle

### `update`

Main thread: retire old images, follow the light, upload when dirty (line 153).

### `construct`

Sampler, connects on_construct/on_destroy<Plant>, draws existing plants, first upload (src/renderer/tree_shade.cpp:16).

### `signals`

onPlant / onPlantDestroyed whenever a Plant is created or destroyed anywhere (line 35, 65).

### `destroy`

Disconnects the signals, waits idle, destroys views and sampler.

## Expected behaviour

- Plants are assumed not to move: a Plant's shadow is drawn where its Transform was when the Plant component was constructed (needs the Transform emplaced before the Plant).
- Plants under 1.5 m cast no shade; plants added before the library exists are ignored.
- A new image is uploaded on every frame where plants came or went or the light moved enough.

## Ordering

Updated after Lights and before SoilMaps and the passes in Renderer::render. Reacts immediately (inside the systems' tick) to Plant creation by Forest, VegetationScatter, etc.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Plant`](../components/Plant.md) | **R** (read) | view, get, on_construct, on_destroy | species of each plant; signals track creation and destruction |
| [`Transform`](../components/Transform.md) | **R** (read) | try_get | root position and scale.y of the plant at construction |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Sky`](../components/Sky.md) | **R** (read) | find | light direction (sun or moon) through skyLight() |
| [`VegetationLibrary`](../components/VegetationLibrary.md) | **R** (read) | find | species height and radius |
| [`RenderSettings`](../components/RenderSettings.md) | **R** (read) | find | treeShadeView(): tree_shade strength |

## Side effects

- GPU uploads of a 4 MB R8 image whenever the shade changes
- Entt signal handlers on Plant

## Tests

- FOREST.* tests/unit/forest.cpp

## See also

- [docs/forest.md](../../forest.md)

