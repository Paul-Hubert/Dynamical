# src/logic/settings

User settings of `dynamical` (the config file) and the graphics levels.

## Files

| File | What |
|---|---|
| `settings.h`, `settings.cpp` | `Settings` (context): window, VR mode, view distance, graphics level, grass kind, ground relief; `load` / `save` of `./config.7.json` with Cereal (JSON), `argument_override` from `key=value` arguments (`grass_kind`, `ground_relief` not saved) |
| `graphics.h`, `graphics.cpp` | `GraphicsPreset` (one level: view distance, ray tracing, lighting per target, probe rays, far plants, textures, relief, grass layers / shadow / see through, LOD bias, normal maps, subsurface, streaming), `Graphics` (context: levels and the current one), `graphics_file`, `loadGraphicsPresets` (warnings and no level on a bad file), `findGraphicsPreset`, `applyGraphicsPreset` |

## Main types and entry points

`Game` emplaces `Settings` (load, save, then the arguments) and `Graphics` (from `resources/graphics.json`); the
`Renderer` applies the level to `RenderSettings` before the command line's own keys. Headless runs have neither:
`ChunkManager` falls back to `Settings::default_view_distance`.

## Systems defined here

None.

Tests: `GRAPHICS.1` to `GRAPHICS.4` (`tests/unit/graphics.cpp`).
