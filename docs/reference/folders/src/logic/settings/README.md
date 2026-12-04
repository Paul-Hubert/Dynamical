# src/logic/settings

User settings and graphics levels: the `Settings` saved in `./config.7.json` and overridden by `key=value` arguments, and the levels of `resources/graphics.json` that set what a frame costs.

## Files

| File | Content |
|---|---|
| [`settings.h`](../../../../../../src/logic/settings/settings.h), [`settings.cpp`](../../../../../../src/logic/settings/settings.cpp) | `Settings`: window, fps, VR mode, view distance, graphics level, grass kind, ground relief; Cereal JSON `load()` (reads the file if it exists, then writes it back), `save()`, `argument_override(argc, argv)` |
| [`graphics.h`](../../../../../../src/logic/settings/graphics.h), [`graphics.cpp`](../../../../../../src/logic/settings/graphics.cpp) | `GraphicsPreset` (one level: view distance, ray tracing, lighting per target, probe rays, far plants, anisotropy, relief, grass layers / shadow / see through, LOD bias, normal maps, subsurface, streaming budgets), `Graphics` (context), `loadGraphicsPresets` (comments allowed; missing values are the code's defaults; a lighting tier is derived from its traced range), `findGraphicsPreset`, `applyGraphicsPreset` |

## Systems

None.

## Components and context variables defined here

- Context: [Settings](../../../../components/Settings.md), [Graphics](../../../../components/Graphics.md).

## How it fits

- `Game` (`src/view/game.cpp`) emplaces `Settings` from the command line and `Graphics` from the file; the `Renderer` applies the chosen level to [RenderSettings](../../../../components/RenderSettings.md) before the command line's own keys; the debug menu switches levels at run time. `ray_tracing` and the texture anisotropies are only read at startup.
- [ChunkManager](../../../../systems/ChunkManager.md) reads `Settings::view_distance` (768 without `Settings`).
- Captures and probes keep the code's defaults unless `graphics=` is given; `high` repeats those defaults.

## Design docs

- [docs/graphics.md](../../../../../graphics.md). Tests `GRAPHICS.*` (`tests/unit/graphics.cpp`).
