---
title: "src/renderer/shaders/include"
kind: folder
generated: tools/gen_reference.py
---
# `src/renderer/shaders/include/`

GLSL headers shared by the scene and lighting shaders; never compiled on their own.

## How it fits together

`scene.glsl` is the entry point of every scene fragment shader: it includes `view.glsl` and `tree_shade.glsl`, and with RAY_TRACING `rays.glsl` and `probes.glsl`, declares the point-light shadows and defines `writeLit`. Compute and full-screen lighting shaders include `view.glsl`, `rays.glsl`, `probes.glsl` directly.

## Files

| File | Role |
|---|---|
| [`probes.glsl`](../../../src/renderer/shaders/include/probes.glsl) | reading the irradiance probes (bindings 7-9): brick lookup through the wrapping index, trilinear L1 light per colour, sun and sky visibility; probeLight() is the ambient light of every scene shader (RAY_TRACING only) |
| [`rays.glsl`](../../../src/renderer/shaders/include/rays.glsl) | ray queries against the TLAS (binding 4) and the geometry table (binding 5): RayGeometry, alpha test of leaves against binding 6 textures, plant volume boxes, traceShadow (RAY_TRACING only) |
| [`scene.glsl`](../../../src/renderer/shaders/include/scene.glsl) | what every scene fragment shader shares: view, lights, tree shade, point lights, and writeLit (one or two outputs depending on RAY_TRACING) |
| [`tree_shade.glsl`](../../../src/renderer/shaders/include/tree_shade.glsl) | treeShade(): samples the crown shadow map (binding 1) with flecks of sun from a noise, faded by distance |
| [`view.glsl`](../../../src/renderer/shaders/include/view.glsl) | set 0 bindings 0 and 3: View UBO (renderer/view_ubo.h) and Lights UBO (renderer/lighting/lights.h); skyColor and skyRadiance mirroring logic/sky/sky.h |

