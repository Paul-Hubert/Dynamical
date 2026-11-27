# renderer.lights

| | |
|---|---|
| Class | `dy::Lights` (`src/renderer/lighting/lights.h`, `src/renderer/lighting/lights.cpp`) |
| Registered | not a system: owned by `Renderer`, always there — scope Pass |
| Params | none |
| Runs | `update(frame, time)` first of the main-thread updates in `Renderer::render()`, before the targets write their view sets |

## Purpose

Fills the `LightsUBO` of the frame (set 0 binding 3 of every scene pipeline, `Lights` of `include/scene.glsl`): the
light that casts shadows (the sun, or the moon at night), the sky colours, the ambient light, what a probe in the open
stores, and the point lights nearest to a viewer. Also provides `lightingView()` (the tier of a target in
`ViewUBO::lighting`).

## Behaviour

- Constructor: when the registry has no `Sky` (scene without the `Sky` system), emplaces a default one (the sun stays
  where the shaders always had it). Creates the `PointLight` storage. One persistently mapped uniform buffer per frame
  slot, published in `Context::lights_buffers`.
- `update`:
  1. `skyLight(Sky)`: direction and disc radius, colour and sun/moon flag, zenith, horizon and night, glow, sun and
     moon discs, ambient sky (w = `sky_light_scale`) and ground; `frame` = (frame count mod 65536, time).
  2. `sky_light[3]`: a `ProbeLight` summed over 256 Fibonacci directions, `skyRadiance` above the horizon and the
     ambient ground light below.
  3. Viewers: the `Camera` position, and the headset (`VRRig::transform() * VRInput::head.position`) when the session runs.
  4. Every `Transform + PointLight` with positive intensity and radius is sorted by (distance to the nearest viewer -
     radius); the first `max_point_lights` (8) go in `points` (position + radius, colour x intensity); their count in
     `ambient_ground.w`.
  5. Copies the UBO into the frame slot's buffer and keeps it (`current()`).
- `lightingView(reg, target)`: (`traced_range`, `sun_rays`, `shadowed_torches`) of `RenderSettings::lighting[target]`.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Sky` | context | RW | find / emplace (constructor), get (update) |
| `PointLight` | component | R | const view |
| `Transform` | component | R | const view |
| `Camera` | context | R | find |
| `VRInput` | context | R | find |
| `VRRig` | context | R | find |
| `RenderSettings` | context | R | find (`lightingView`) |

## Side effects

- Writes host-visible uniform memory of the frame slot.

## Interactions

- `Sky` system moves the sun; `Torch` moves `PointLight` entities.
- Read by every scene shader, `SkyPass`, the probes (`probe_update`), the sun rays.

## Tests and scenes

`LIGHT.1` to `LIGHT.5` (`tests/unit/lighting.cpp`) cover `skyLight`, `skyRadiance`, `ProbeLight`; captures
`lighting*.capture.json` (`lighting_torch` for point lights).
