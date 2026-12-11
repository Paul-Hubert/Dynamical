---
title: "renderer:Lights"
kind: renderer
generated: tools/gen_reference.py
class: "Lights"
scope: ""
---
# renderer:Lights
Fills the LightsUBO of the frame (set 0 binding 3): the sun or moon, sky colours, ambient light, the open-sky probe light and the 8 point lights nearest to a viewer.
| | |
|---|---|
| Kind | renderer |
| Class | `Lights` |
| Needs renderer | yes |
| Sources | [`src/renderer/lighting/lights.h:41`](../../../src/renderer/lighting/lights.h#L41), [`src/renderer/lighting/lights.cpp:18`](../../../src/renderer/lighting/lights.cpp#L18), [`src/renderer/lighting/lights.cpp:39`](../../../src/renderer/lighting/lights.cpp#L39), [`src/renderer/lighting/lights.cpp:98`](../../../src/renderer/lighting/lights.cpp#L98) |

## Functionality

**Construction** (src/renderer/lighting/lights.cpp:18): emplaces a default `Sky` when no `Sky` system made one (the sun stays where it always was), ensures the `PointLight` storage, and creates one mapped uniform buffer per frame in flight, published in `ctx.lights_buffers` for `writeViewSet`.

**update(frame, time)** (line 39, first thing of `Renderer::render`): `skyLight(Sky)` gives the light direction/radius/colour, zenith, horizon, night, glow, sun and moon discs and ambient terms; `frame` = frames drawn (mod 65536) and seconds. The open-sky light a probe would store (`ProbeLight`) is integrated over 256 Fibonacci directions (sky radiance above the horizon, ambient ground below). Viewers are the `Camera` position and, when `VRInput::session_running`, the head placed by `VRRig`. Every `Transform` + `PointLight` with positive intensity and radius is sorted by distance to the nearest viewer minus its radius; the nearest 8 are written (position + radius, colour x intensity), their count in `ambient_ground.w`.

`lightingView(reg, target)` (line 98) is the helper the targets use for `ViewUBO::lighting`: `RenderSettings::lighting[target]` traced range, sun rays, shadowed torches.

## Lifecycle

### `update`

Main thread, first update of Renderer::render (line 39).

### `construct`

Emplaces Sky if absent, PointLight storage, per-frame UBOs (src/renderer/lighting/lights.cpp:18).

### `destroy`

Clears ctx.lights_buffers.

## Expected behaviour

- A scene without the Sky system still has a Sky context variable (default sun).
- At most 8 point lights, the nearest to any viewer (desktop camera or running headset).
- Lights with intensity <= 0 or radius <= 0 are ignored.

## Ordering

Updated before every pass update and before the targets write their view sets. Reads the Sky the `Sky` system advanced during the tick and PointLights moved by `Torch`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`PointLight`](../components/PointLight.md) | **R** (read) | view | colour, intensity, radius |
| [`Transform`](../components/Transform.md) | **R** (read) | view | position of the point light |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Sky`](../components/Sky.md) | **RW** (readwrite) | find, emplace, get | emplaced when absent (constructor); read every frame through skyLight() |
| [`Camera`](../components/Camera.md) | **R** (read) | find | desktop viewer position |
| [`VRInput`](../components/VRInput.md) | **R** (read) | find | session_running, head pose |
| [`VRRig`](../components/VRRig.md) | **R** (read) | find | headset viewer placement |
| [`RenderSettings`](../components/RenderSettings.md) | **R** (read) | find | lightingView(): lighting[target] tier |

## Side effects

- Writes a host-visible uniform buffer each frame

## Tests

- LIGHT.* tests/unit/lighting.cpp
- captures tests/capture/lighting*.capture.json

## See also

- [docs/lighting.md](../../../docs/lighting.md)
- [docs/lighting/built.md](../../../docs/lighting/built.md)

