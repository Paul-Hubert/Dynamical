---
title: "src/logic/sky"
kind: folder
generated: tools/gen_reference.py
---
# `src/logic/sky/`

Time of day and the light of the sky: the Sky context variable, the Sky and Torch systems, and the sun/moon/sky-light model mirrored by the shaders.

## How it fits together

`Sky` (time in hours, day length, latitude, declination) is set by the `Sky` system from the scene params (`time`, `day_length` scene variables) and advanced each frame; `day_length` defaults to 1440 s, 0 in deterministic runs. `sunDirection`, `moonDirection`, `skyLight` (one directional light: the brighter of sun and moon, sky gradient, glow, night factor, discs, ambient sky and ground light integrated over the hemisphere), `skyColor` and `skyRadiance` are the CPU model, mirrored by `shaders/include/view.glsl` (`skyColor`, `skyRadiance`; sky.h names it include/sky.glsl); the renderer's `Lights`, `TreeShade` and `SkyPass` consume them.

`Torch` creates a `Transform` + `PointLight` entity, carried in front of the desktop camera or fixed, for night scenes (`forest_torch`, `tautavel_walk_torch`). `registerSky()` registers both systems.

## Files

| File | Role |
|---|---|
| [`sky.cpp`](../../../src/logic/sky/sky.cpp) | sky light model (`skyLight`, `skyColor`, `skyRadiance`, sun and moon directions), `SkySys`, `TorchSys`, `registerSky` |
| [`sky.h`](../../../src/logic/sky/sky.h) | `Sky`, `SkyLight`, `sky_light_scale`, model functions, `SkySys`, `TorchSys` |

## Systems implemented here

- [Sky](../systems/Sky.md): Sets the scene's Sky context variable (time of day, day length, latitude, season) and advances the time of day.
- [Torch](../systems/Torch.md): A point light of the scene: one Transform + PointLight entity, optionally carried in front of the desktop camera.

## Components and context types defined here

- [`Sky`](../components/Sky.md) (context): The time of day and the place on Earth; the sun, the moon and the sky light follow from it.

