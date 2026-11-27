# Sky

| | |
|---|---|
| Class | `dy::SkySys` (`src/logic/sky/sky.h`, `src/logic/sky/sky.cpp`) |
| Registered | `src/logic/sky/sky.cpp` (`registerSky`, called by `registerSimSystems`) — scope Host, needs renderer no |
| Params | `time` (float, 10.3349): hours at the start; `day_length` (float, left out or negative: 1440, and 0 in fixed-clock runs): seconds of play for a day, 0 stops the sun; `latitude` (float, 42.8): degrees; `declination` (float, 14.787): degrees, the season |
| Runs | host pre; anywhere before the renderer reads the sky (`renderer->render()` after both lists). The terrain scenes list it after `DebugMenu` with `time` and `day_length` from the scene variables of `common/desktop.json` |

## Purpose

Sets the time of day of the scene and moves it. The `Sky` context variable is all the lighting needs: `skyLight(sky)`
(`src/logic/sky/sky.cpp`, mirrored by `shaders/include/view.glsl`) derives from it the sun and moon directions (east
+X, north -Z), the one directional light, the sky colours and the ambient light.

## Behaviour

**Constructor**: builds a `Sky` from the params. When `day_length` is absent or negative it is
`Sky::default_day_length` (1440 s: 24 minutes a day, an hour a minute) unless the context has `RunArgs` and
`RunArgs::deterministic()` is true (captures, probes), where it is 0 so that shots compare with their goldens.
`insert_or_assign` puts it in the context at construction (before preinit), replacing any earlier one.

**tick(dt)**: when `day_length > 0`, `time = fmod(time + dt × 24 / day_length, 24)`, wrapped into [0, 24).

No preinit, init or finish. Without this system in a scene, the renderer's `Lights` emplaces a default `Sky` with
`day_length` 0, whose sun sits where the shaders always had it (`LIGHT.1`).

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Sky` | context | RW | insert_or_assign (constructor), time advanced in tick |
| `RunArgs` | context | R | find (constructor) |

## Side effects

None.

## Interactions

- Read by the renderer (`Lights`, `SkyPass`, the view UBOs, the probes) through `skyLight()`; the debug menu may edit it.
- The time is frame time (`dt` of the frame), so it stops when the frame clock is fixed and `day_length` 0.

## Tests and scenes

`LIGHT.4` (`tests/unit/lighting.cpp`) builds `SkySys` with explicit and default params; `LIGHT.1` to `LIGHT.3` test
`sunDirection`, `skyLight` and `skyColor`; shots `tests/capture/lighting*.capture.json`.
