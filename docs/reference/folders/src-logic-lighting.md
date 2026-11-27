# src/logic/lighting

The part of the irradiance probes (docs/lighting.md) that needs no GPU, shared by the renderer's `ProbeVolume` and the
tests; mirrored by `include/probes.glsl` and `probe_update.rt.comp.glsl`.

## Files

| File | What |
|---|---|
| `probes.h`, `probes.cpp` | `probes::` constants (65³ probes a chunk, 4 m apart, `index`, `Class`: Rock, Fill, Active, Open; `reach` 8 m), `PlantBounds`, `ProbeClasses` and `classifyProbes` (which probes of a chunk are traced or filled, from its densities and the plants), `ProbeLight` (L1 light per colour folded with the cosine), `fibonacciDirection`, `ProbeBricks` (bricks in pages of 8 found through a 16³ wrapping table) |

## Main types and entry points

`classifyProbes`, `ProbeLight`, `ProbeBricks`. No ECS types: nothing here is a component or context variable.

## Systems defined here

None.

Tests: `LIGHT.5` to `LIGHT.7` (`tests/unit/lighting.cpp`).
