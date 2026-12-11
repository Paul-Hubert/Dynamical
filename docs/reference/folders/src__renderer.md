---
title: "src/renderer"
kind: folder
generated: tools/gen_reference.py
---
# `src/renderer/`

The Vulkan renderer: `Renderer` owns the context, two render targets (desktop window, OpenXR headset) recorded in parallel every frame, the lighting helpers and the scene passes. It reads the registry (components and context variables) on the main thread and only through const access while recording.

## How it fits together

Entry point: `Renderer` (renderer.h), created by `Game` before the systems; `prepare()` before the systems tick, `render()` after. Frame data flow: systems write components (Transform, Plant, Animal/AnimalPose, ModelRenderable, chunks via ChunkManager/ChunkGenerator/Terrain) and context (Camera, VRRig, Sky, RenderSettings) -> `render()` updates on the main thread `Lights` (lighting/), `TreeShade` (tree_shade.h), `SoilMaps` (terrain/), every pass's `update()` (passes/), and with ray tracing `PlantVolumes::prepare`, `RayScene`, `ProbeVolume`, `PlantVolumes::update` -> transfer and compute submits -> `ClassicRender` (classic_render/) and `VRRender` (vr_render/) write their ViewUBOs (view_ubo.h, set 0 binding 0) and record the passes concurrently (`ScenePass::record`, const registry) -> one graphics submit, present, xrEndFrame.

Subfolders: `context/` (Vulkan/OpenXR/SDL objects, `Context*` context variable), `passes/` (ScenePass implementations), `lighting/` (sun/moon UBO, ray tracing, probes, plant volumes, sun visibility), `terrain/` (the `Terrain` system that meshes chunks on the GPU, soil maps, chunk layer tables), `model/` (glTF loading, ModelManager), `util/` (pipelines, textures, VMA wrappers), `shaders/`.

## Files

| File | Role |
|---|---|
| [`renderer.cpp`](../../../src/renderer/renderer.cpp) | Renderer: creation of context, settings, helpers and passes; prepare/render frame loop (updates, submits, parallel recording); captures; finish |
| [`renderer.h`](../../../src/renderer/renderer.h) | Renderer class declaration |
| [`scene_pass.h`](../../../src/renderer/scene_pass.h) | RenderTarget, RenderView, ScenePass interface (createPipeline, update on the main thread, record concurrently and read only, overlay), PassZones for the profiler |
| [`tree_shade.cpp`](../../../src/renderer/tree_shade.cpp) | TreeShade: crown shadow discs splatted on a wrapping 2048 m map from Plant signals, follows the sun, uploads; treeShadeView() |
| [`tree_shade.h`](../../../src/renderer/tree_shade.h) | TreeShade declaration and constants (size, reach, follow) |
| [`view_ubo.h`](../../../src/renderer/view_ubo.h) | ViewUBO: set 0 binding 0 of every scene pipeline (view-projection, position + time, tree shade, inverse, previous matrices, lighting tier) |

## Subfolders

- [`classic_render/`](src__renderer__classic_render.md): The desktop render target: swapchain render pass and framebuffers, per-frame command buffer and view set, Camera-driven ViewUBO, optional SunVisibility, GPU pass timings and captures.
- [`context/`](src__renderer__context.md): The GPU and windowing context: OpenXR first (it chooses extensions and GPU), SDL window, Vulkan instance and device (+ VMA, ray query support), transfer and compute queues, swapchain, GPU profiler; ga
- [`lighting/`](src__renderer__lighting.md): The lighting on the GPU: the per-frame lights UBO, and with ray tracing the ray scene (acceleration structures), the irradiance probes, the baked plant volumes and the per-pixel sun visibility.
- [`model/`](src__renderer__model.md): glTF models: loading through tinygltf into one GPU vertex/index buffer per file (ModelC on its own entity) and the ModelManager cache context variable.
- [`passes/`](src__renderer__passes.md): The ScenePass implementations listed in a scene's `renderer.passes` (terrain, grass, vegetation, animals, model, ui) plus the sky pass every renderer draws first.
- [`shaders/`](src__renderer__shaders.md): GLSL sources of every pipeline, compiled to SPIR-V by CMake with glslangValidator --target-env vulkan1.1 into resources/shaders/<name>.spv. Scene fragment shaders are compiled twice (plain and `.rt.sp
- [`terrain/`](src__renderer__terrain.md): Terrain on the GPU: the `Terrain` system (TerrainSys) that turns chunk densities into meshes with the marching cubes compute shader and manages mesh slots, the soil maps of the chunks, and the chunk->
- [`util/`](src__renderer__util.md): Vulkan/OpenXR helpers with no registry access: graphics pipeline creation, shader loading, texture decoding and upload, VMA buffer/image RAII wrappers, error checks.
- [`vr_render/`](src__renderer__vr_render.md): The OpenXR headset render target and its controller input: session events, frame loop, per-eye views placed by VRRig, VRActions writing VRInput.

## Systems implemented here

- [renderer:Renderer](../systems/renderer_Renderer.md): Owns the Vulkan context, both render targets, the lighting helpers and the scene passes; prepare() waits and acquires, render() updates every helper and pass on the main thread, submits transfer -> compute -> graphics and records both targets in parallel.
- [renderer:TreeShade](../systems/renderer_TreeShade.md): Splats the crown shadows of every Plant taller than 1.5 m as two soft discs on a 2048 m wrapping map seen from above (set 0 binding 1), following Plant signals and the sun direction.

