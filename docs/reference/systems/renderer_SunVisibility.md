---
title: "renderer:SunVisibility"
kind: renderer
generated: tools/gen_reference.py
class: "SunVisibility"
scope: ""
---
# renderer:SunVisibility
With ray tracing, one per target: the images the scene passes draw in (colour, sun, depth), the per-pixel sun rays filtered over time, and the composite into the image the target shows. Does not touch the registry.
| | |
|---|---|
| Kind | renderer |
| Class | `SunVisibility` |
| Needs renderer | yes |
| Sources | [`src/renderer/lighting/sun_visibility.h:26`](../../../src/renderer/lighting/sun_visibility.h#L26), [`src/renderer/lighting/sun_visibility.cpp:36`](../../../src/renderer/lighting/sun_visibility.cpp#L36), [`src/renderer/lighting/sun_visibility.cpp:234`](../../../src/renderer/lighting/sun_visibility.cpp#L234) |

## Functionality

Created by `ClassicRender` (one eye) and `VRRender` (one per eye) when ray tracing is enabled; it keeps a registry reference but never reads or writes it.

**Construction** (src/renderer/lighting/sun_visibility.cpp:36): per eye the `colour` (alpha: how far over the surface the sun ray starts), `sun` and depth (`ctx.sceneDepthFormat()`, with stencil where available) targets, the `rays` image and two `visibility` images in turn; the scene render pass with two colour attachments; pipelines `fullscreen.vert.glsl` + `sun_visibility.rt.frag.glsl` (trace), `sun_resolve.frag.glsl` (temporal resolve), `composite.frag.glsl` (into the final pass).

**beginFrame()** (main thread, from `updateView`) swaps the visibility image and counts history. **beginScene/endScene** wrap the scene passes. **trace()** (line 234) draws the ray pass then the resolve pass with the target's view set (rays within `ViewUBO::lighting.x` traced range; beyond it the probes' sun term). **composite()** draws colour + sun x visibility in the final render pass, before the overlays.

## Lifecycle

### `record`

beginScene / endScene / trace / composite on the target's recording thread (lines 194-240).

### `construct`

Images, render passes, pipelines per target (src/renderer/lighting/sun_visibility.cpp:36).

### `beginFrame`

Main thread, once a frame (line 189).

## Expected behaviour

- Reads no component or context variable.
- The first frame has no history; the resolve takes the mean of the rays around a pixel without a past.

## Ordering

Inside ClassicRender::record / VRRender::record: scene passes -> trace -> composite -> overlays.

## Components (read / write)

_None._

## Context variables (read / write)

_None._

## Side effects

- GPU images and full-screen draws per target and eye

## Tests

- LIGHT.* tests/unit/lighting.cpp
- captures tests/capture/lighting*.capture.json

## See also

- [docs/lighting.md](../../../docs/lighting.md)
- [docs/lighting/built.md](../../../docs/lighting/built.md)

