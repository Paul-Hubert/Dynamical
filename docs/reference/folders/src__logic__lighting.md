---
title: "src/logic/lighting"
kind: folder
generated: tools/gen_reference.py
---
# `src/logic/lighting/`

The CPU part of the irradiance probes, without GPU or registry: probe constants, classification of a chunk's probes, the L1 probe light, Fibonacci directions and the brick atlas allocator.

## How it fits together

Used by `ProbeVolume` (src/renderer/lighting/probe_volume.cpp: `classifyProbes` from `ChunkVolume::values` and plant bounds, `ProbeBricks` for pages and the wrapping 16³ index) and `Lights` (`ProbeLight` and `fibonacciDirection` for the open-sky light). Mirrored by include/probes.glsl and probe_update.rt.comp.glsl. Tested by LIGHT.* (tests/unit/lighting.cpp). Defines no component or context variable.

## Files

| File | Role |
|---|---|
| [`probes.cpp`](../../../src/logic/lighting/probes.cpp) | classifyProbes (Rock/Fill/Active/Open by dilation of the air near ground and plants), fibonacciDirection, ProbeBricks allocate/release/find |
| [`probes.h`](../../../src/logic/lighting/probes.h) | probes:: constants (65³ a brick, 4 m spacing, 8 m reach), PlantBounds, ProbeClasses, ProbeLight, ProbeBricks |

