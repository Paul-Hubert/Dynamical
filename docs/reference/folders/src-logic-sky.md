# src/logic/sky

The time of day and what it lights: sun and moon positions, the one directional light, the sky colours and ambient
light (mirrored by the shaders), and the systems that set the sky and carry a torch.

## Files

| File | What |
|---|---|
| `sky.h`, `sky.cpp` | `Sky` (context), `SkyLight`, `sky_light_scale`, `sunDirection`, `moonDirection` (a full moon), `skyLight` (sun through the air mass, moon at night, sky colours, ambient sky and ground from a hemisphere integral), `skyColor`, `skyRadiance`; `SkySys`, `TorchSys`, `registerSky` |

## Main types and entry points

`skyLight(reg.ctx().get<Sky>())` is what the renderer's `Lights` and `SkyPass` use each frame; the world has east along
+X and north along -Z. Without a `Sky` system the renderer emplaces a default `Sky` whose sun does not move.

## Systems defined here

[Sky](../systems/Sky.md), [Torch](../systems/Torch.md) (registered in `sky.cpp`).

Tests: `LIGHT.1` to `LIGHT.4` (`tests/unit/lighting.cpp`).
