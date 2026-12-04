# src/logic/sky

The time of the day and what lights the world because of it: the sun and the moon from the hour, the latitude and the season, the one directional light, the colours of the sky and the ambient light. And the torch, a point light of the scene. The shaders mirror the functions here (`shaders/include/sky.glsl`, `view.glsl`).

## Files

| File | Content |
|---|---|
| [`sky.h`](../../../../../../src/logic/sky/sky.h), [`sky.cpp`](../../../../../../src/logic/sky/sky.cpp) | `Sky` (context: time, day_length, latitude, declination), `SkyLight` (sun, moon, the directional light, zenith / horizon / glow, discs, night, ambient sky and ground), `sunDirection`, `moonDirection`, `skyLight`, `skyColor`, `skyRadiance`, `sky_light_scale`; the systems `SkySys` and `TorchSys`; `registerSky()` |

## Systems

| System | Scope | What it does |
|---|---|---|
| [Sky](../../../../systems/Sky.md) | Host | sets the `Sky` from the scene and moves its time a day in `day_length` seconds |
| [Torch](../../../../systems/Torch.md) | Host | one `PointLight` entity, carried at an offset from the desktop camera or left in place |

## Components and context variables defined here

- Context: [Sky](../../../../components/Sky.md). `SkyLight` is a value computed from it, not stored in the registry.
- The torch's [PointLight](../../../../components/PointLight.md) is defined in [src/logic/components](../components/README.md).

## How it fits

- The renderer's `Lights` (`src/renderer/lighting/lights.cpp`) calls `skyLight()` on the `Sky` every frame (and emplaces a default `Sky` when no Sky system ran), picks the nearest `PointLight`s, and fills the view and lights uniforms; `SkyPass` draws the sky first. `Lights` also uses `skyRadiance`, what a ray that misses everything brings back (the shaders' copy serves the traced rays and the probes).
- World axes: east +X, north -Z (CLAUDE.md conventions).

## Design docs

- [docs/lighting.md](../../../../../lighting.md), [docs/lighting/built.md](../../../../../lighting/built.md).
