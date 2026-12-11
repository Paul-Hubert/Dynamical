---
title: "Sky"
kind: system
generated: tools/gen_reference.py
class: "SkySys"
scope: "Host"
---
# Sky
Sets the scene's Sky context variable (time of day, day length, latitude, season) and advances the time of day.
| | |
|---|---|
| Kind | system |
| Class | `SkySys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/logic/sky/sky.h:67`](../../../src/logic/sky/sky.h#L67), [`src/logic/sky/sky.cpp:126`](../../../src/logic/sky/sky.cpp#L126), [`src/logic/sky/sky.cpp:145`](../../../src/logic/sky/sky.cpp#L145), [`src/logic/sky/sky.cpp:54`](../../../src/logic/sky/sky.cpp#L54) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `time` | float | 10.3349 | hours (0-24) the scene starts at (`Sky::default_time`, an August morning) |
| `day_length` | float | -1 | seconds of play for a whole day, 0 stops the sun. Absent or negative: 1440 (24 minutes a day), but 0 in deterministic runs (captures, probes) |
| `latitude` | float | 42.8 | degrees (Tautavel) |
| `declination` | float | 14.787 | degrees: the season (23.4 midsummer, 0 equinox, -23.4 midwinter) |

## Functionality

The **constructor** (not preinit) builds a `Sky` from the params and stores it with `ctx().insert_or_assign`, replacing any `Sky` already there. When `day_length` is absent or negative it becomes `Sky::default_day_length` (1440 s) unless `RunArgs::deterministic()`, in which case 0: captures and probes compare with goldens, so their sun does not move unless the scene asks.

**tick**: when `day_length > 0`, `time += dt * 24 / day_length`, wrapped into [0, 24).

Everything else is computed from the `Sky` by the free functions of `src/logic/sky/sky.cpp` that the renderer calls: `sunDirection` / `moonDirection` (hour angle `(time - 12) * 15` degrees, a full moon 165 degrees behind, east +X, north -Z), and `skyLight` (`src/logic/sky/sky.cpp:54`): the sun's colour through the air mass (Kasten-Young), the moon's light once the sun is well under, the brighter of the two as the one directional light, zenith/horizon/glow colours of the sky, night factor, disc brightness, and the ambient light of the sky integrated over the upper hemisphere (12 x 24 directions) plus the light bounced from the ground. `shaders/include/view.glsl` mirrors it on the GPU (`skyColor`, `skyRadiance`). `Lights` (renderer) and `TreeShade` read the `Sky` every frame; `Lights` creates a default `Sky` when a scene has no Sky system (the sun then stays at the old fixed direction).

## Lifecycle

### `tick`

Advances `Sky::time` by `dt * 24 / day_length` hours (wrapping at 24) when the day length is positive.

## Expected behaviour

- After construction `ctx().get<Sky>()` holds the params; `day_length` is 0 in deterministic runs unless given.
- With `day_length` L > 0 the time of day goes round 24 h in L seconds of frame time.
- With `day_length` 0 the sun does not move.
- The sun rises in the east (+X) and sets in the west (LIGHT.1); default time puts it where the shaders had it before the Sky existed.

## Ordering

Host pre tick; scenes put it after `DebugMenu` and before `ChunkManager`. Order barely matters: the renderer reads the `Sky` after the systems tick. Every terrain scene declares the scene variables `time` and `day_length` and passes them: `base`, `forest`, `forest_walk`, `forest_torch`, `forest_herds`, `forest_herds_watch`, `tautavel_walk`, `tautavel_walk_torch`, `vegetation_test`, `animals_test`, `animals_gait`, `ik_walk_terrain`, `player_fps`, `player_vr`, `player_horse`, `sphere_view`, `sphere_view_heuristic`, `vr_roller`, `wheel_view`, `walker_terrain_view`, `walker_demo_terrain_view`, `animal_terrain_view`.

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Sky`](../components/Sky.md) | **RW** (readwrite) | insert_or_assign, get | set in the constructor from the params; `time` advanced every tick |
| [`RunArgs`](../components/RunArgs.md) | **R** (read) | find | `deterministic()`: default day length 0 |

## Side effects

- Replaces any existing `Sky` context variable at construction

## Scenes

| Scene | Lane |
|---|---|
| `animal_terrain_view` | host.pre |
| `animals_gait` | host.pre |
| `animals_test` | host.pre |
| `base` | host.pre |
| `forest` | host.pre |
| `forest_herds` | host.pre |
| `forest_herds_watch` | host.pre |
| `forest_torch` | host.pre |
| `forest_walk` | host.pre |
| `ik_walk_terrain` | host.pre |
| `player_fps` | host.pre |
| `player_horse` | host.pre |
| `player_vr` | host.pre |
| `sphere_view` | host.pre |
| `sphere_view_heuristic` | host.pre |
| `tautavel_walk` | host.pre |
| `tautavel_walk_torch` | host.pre |
| `vegetation_test` | host.pre |
| `vr_roller` | host.pre |
| `walker_demo_terrain_view` | host.pre |
| `walker_terrain_view` | host.pre |
| `wheel_view` | host.pre |

## Tests

- LIGHT.1-LIGHT.4 tests/unit/lighting.cpp
- tests/capture/lighting.capture.json
- tests/capture/lighting_torch.capture.json

## See also

- [docs/lighting.md](../../../docs/lighting.md)
- [docs/lighting/built.md](../../../docs/lighting/built.md)

