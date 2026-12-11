---
title: "src/logic/settings"
kind: folder
generated: tools/gen_reference.py
---
# `src/logic/settings/`

dynamical's persistent Settings (config.7.json, key=value overrides) and the graphics levels of resources/graphics.json.

## How it fits together

`Settings` (context variable, `dynamical` only) is loaded from `./config.7.json` with Cereal, saved back, then overridden by the command line keys (window size, fullscreen, fps, vr_mode, view_distance, graphics, grass_kind, ground_relief). `ChunkManager` reads its `view_distance`; the window, VR context and passes read the rest.

`graphics.*`: `GraphicsPreset` holds every value a level sets (view distance, ray tracing, lighting per target, probe rays, far plants, anisotropy, relief, grass layers/shadow/see-through, LOD bias, normal maps, subsurface, streaming); `loadGraphicsPresets` reads `resources/graphics.json` (values a level omits stay the code defaults), `findGraphicsPreset`, `applyGraphicsPreset` (into `RenderSettings`). The `Graphics` context variable (presets + current) is emplaced by `Game` and applied by the `Renderer` before the command line's own keys; `high` equals the code defaults (GRAPHICS.*).

## Files

| File | Role |
|---|---|
| [`graphics.cpp`](../../../src/logic/settings/graphics.cpp) | graphics.json parsing and `applyGraphicsPreset` |
| [`graphics.h`](../../../src/logic/settings/graphics.h) | `GraphicsPreset`, `Graphics`, `graphics_file`, preset functions |
| [`settings.cpp`](../../../src/logic/settings/settings.cpp) | config file load/save and argument overrides |
| [`settings.h`](../../../src/logic/settings/settings.h) | `Settings` |

## Components and context types defined here

- [`Graphics`](../components/Graphics.md) (context): The levels of resources/graphics.json and the one applied.
- [`Settings`](../components/Settings.md) (context): dynamical's settings, saved to ./config.7.json (Cereal JSON) and overridable with key=value arguments.

