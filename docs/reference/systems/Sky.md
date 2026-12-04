# Sky

`SkySys` · [`src/logic/sky/sky.cpp`](../../../src/logic/sky/sky.cpp) · scope Host · renderer no · folder [src/logic/sky](../folders/src/logic/sky/README.md)

Sets the scene's [Sky](../components/Sky.md) context variable (time of the day, latitude, season) and turns the time forward: a whole day passes in `day_length` seconds of play. The sun, the moon, the one directional light, the sky colours and the ambient light all follow from the `Sky` through `skyLight()`, which the renderer calls every frame.

## Behaviour

**Constructor** (when the scene builds the system, before any preinit):

1. Starts from a default `Sky` (time 10.3349 h, latitude 42.8, declination 14.787) and reads `time`, `latitude`, `declination` from the params.
2. `day_length` from the params; when it is left out or negative it is 1440 s (24 minutes a day), except in fixed-clock runs (`RunArgs::deterministic()`: captures and probes), where it is 0 so their sun stays where it was.
3. `reg.ctx().insert_or_assign(sky)`: replaces any `Sky` already there.

**tick(dt)**: when `day_length > 0`, `time = fmod(time + dt x 24 / day_length, 24)`, kept in `[0, 24)`. With `day_length` 0 nothing changes.

What the renderer derives (`skyLight`, mirrored by `shaders/include/sky.glsl`): sun direction from the hour angle `(time - 12) x 15` degrees, the declination and the latitude (east +X, north -Z); a full moon 165 degrees behind; the sun's colour through the air mass (Kasten and Young), the moon's once the sun is well under; whichever is brighter is the one directional light; sky zenith, horizon and glow colours blended between day, low sun and night; the ambient light integrated over the sky.

Without a Sky system the renderer's `Lights` emplaces a default `Sky` and the sun stays at `normalize(0.5, 1, 0.5)` (test `LIGHT.1`).

## Parameters

| Param | Default | Meaning |
|---|---|---|
| `time` | 10.3349 | hours, where the day starts |
| `day_length` | -1 | seconds of play a day; 0 stops the sun; negative or missing: 1440, and 0 in fixed-clock runs |
| `latitude` | 42.8 | degrees (Tautavel) |
| `declination` | 14.787 | degrees: the season (23.4 midsummer, 0 equinox, -23.4 midwinter) |

Scenes pass `time: ${time}` and `day_length: ${day_length}`, scene variables declared in `common/desktop.json` (10.3349 and -1).

## Components

None.

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [Sky](../components/Sky.md) | create, write | preinit | set in the constructor (`insert_or_assign`) |
| [Sky](../components/Sky.md) | readwrite | tick | time moved forward |
| [RunArgs](../components/RunArgs.md) | read | preinit | fixed-clock runs stop the sun by default (optional) |

## Side effects

None.

## Order and dependencies

- Anywhere in the host's pre list; the renderer reads the `Sky` after the systems tick. Torches ([Torch](Torch.md)) and the probes light the rest.
- Scenes: `base` and every terrain scene: `animal_terrain_view`, `animals_gait`, `animals_test`, `forest`, `forest_herds`, `forest_herds_watch`, `forest_torch`, `forest_walk`, `ik_walk_terrain`, `player_fps`, `player_horse`, `player_vr`, `sphere_view`, `sphere_view_heuristic`, `tautavel_walk`, `tautavel_walk_torch`, `vegetation_test`, `vr_roller`, `walker_demo_terrain_view`, `walker_terrain_view`, `wheel_view`.

## Tests

- `LIGHT.4 the Sky system starts where the scene says and turns the sun a day in day_length` (`tests/unit/lighting.cpp`).
- `LIGHT.1` to `LIGHT.3` (`tests/unit/lighting.cpp`) cover `sunDirection`, `skyLight`, `skyColor`.
- `T2.4 base system list` (`tests/unit/base_scene.cpp`); the `lighting*` captures.
