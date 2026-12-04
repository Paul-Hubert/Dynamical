# src/logic/lighting

The part of the irradiance probes that needs no GPU: which probes of a chunk's brick are traced, the light a probe stores, and where the chunks' bricks sit in the 3D atlas. Mirrored by `shaders/include/probes.glsl` and `probe_update.rt.comp.glsl`; used by the renderer's `ProbeVolume`.

## Files

| File | Content |
|---|---|
| [`probes.h`](../../../../../../src/logic/lighting/probes.h), [`probes.cpp`](../../../../../../src/logic/lighting/probes.cpp) | `probes::` constants (65³ probes a brick, one per density sample, 4 m apart; `reach` 8 m); `probes::Class` (Rock, Fill, Active, Open); `PlantBounds`; `classifyProbes` (air within reach of the ground or a plant is Active, ground next to air is Fill, by box dilation of the density masks); `ProbeLight` (L1 spherical harmonics per colour, folded with the cosine); `fibonacciDirection`; `ProbeBricks` (pages of 8 bricks, 130³ texels, a 16³ wrapping indirection table) |

## Systems

None.

## Components and context variables defined here

None: these are plain types owned by the renderer's `ProbeVolume` (`src/renderer/lighting/probe_volume.*`), which reads `ChunkVolume`s and `Plant`s to classify probes and reports in [LightingStats](../../../../components/LightingStats.md).

## How it fits

- Inputs come from [src/logic/terrain](../terrain/README.md) (chunk densities) and [src/logic/vegetation](../vegetation/README.md) (plant bounds); the light of a ray that misses comes from the sky of [src/logic/sky](../sky/README.md), mirrored in the shaders.
- `RenderSettings::probe_rays_per_frame` and `rays_per_probe` ([RenderSettings](../../../../components/RenderSettings.md)) set the budget.

## Design docs

- [docs/lighting.md](../../../../../lighting.md), [docs/lighting/built.md](../../../../../lighting/built.md). Tests `LIGHT.5` to `LIGHT.7` (`tests/unit/lighting.cpp`).
