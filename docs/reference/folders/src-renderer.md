# src/renderer

The Vulkan renderer. It is not made of registered systems but of a `Renderer` that the `Game` drives
(`prepare()` before the systems tick, `render()` after), scene passes that draw what the registry holds, and per-frame
stages (lights, tree shade, soil maps, ray tracing) that read the registry on the main thread. Two render targets are
recorded in parallel every frame: the desktop window (`classic_render/`) and the OpenXR headset (`vr_render/`).
The one registered system defined here is `Terrain` (`terrain/terrain_sys.*`, registered in `src/view/register_view.cpp`).

Conventions: world Y up, -Z forward; Vulkan clip space; `ViewUBO` at set 0 binding 0, tree shade 1, soil maps 2,
lights 3, and with ray tracing the TLAS 4, geometry table 5, ray textures 6, probe index 7, probe pages 8-9, plant
volumes 10-12 (`Context::writeViewSet`). `update()` of a pass runs on the main thread, `record()` concurrently for both
targets and only reads (`const entt::registry&`).

## Files

| File | What |
|---|---|
| `renderer.h`, `renderer.cpp` | `Renderer`: owns `Context`, lighting stages, targets and passes; frame fence, update order, transfer → compute → graphics submissions, parallel recording, captures |
| `scene_pass.h` | `ScenePass` interface (`name`, `supports`, `overlay`, `createPipeline`, `update`, `record`), `RenderTarget`, `RenderView`, `PassZones` (profiler zone names) |
| `view_ubo.h` | `ViewUBO`: view projection, position + time, tree shade, inverse, previous view projection and position, lighting tier |
| `tree_shade.h`, `tree_shade.cpp` | `TreeShade`: crown shadows of the plants on a 2048 m wrapping map, followed through `Plant` signals; `treeShadeView` |

## Subfolders

| Folder | What |
|---|---|
| [`classic_render/`](src-renderer-classic_render.md) | desktop window target |
| [`context/`](src-renderer-context.md) | Vulkan / OpenXR / SDL context, device, queues, transfer, compute, swapchain, profiler |
| [`lighting/`](src-renderer-lighting.md) | lights UBO, ray scene, sun visibility, probes, plant volumes |
| [`model/`](src-renderer-model.md) | glTF models: `ModelC`, `ModelManager`, loader |
| [`passes/`](src-renderer-passes.md) | the scene passes |
| [`shaders/`](src-renderer-shaders.md) | GLSL shaders compiled to SPIR-V by the build ([`include/`](src-renderer-shaders-include.md)) |
| [`terrain/`](src-renderer-terrain.md) | marching cubes system, chunk layers, soil maps |
| [`util/`](src-renderer-util.md) | Vulkan helpers: pipelines, textures, VMA wrappers, OpenXR helpers |
| [`vr_render/`](src-renderer-vr_render.md) | headset target and OpenXR actions |

## Main types and entry points

- `Renderer` (`Renderer(reg, RendererDef)`, `preinit`, `init`, `prepare`, `render`, `finish`, `requestCapture`, `takeCapture`).
- `ScenePass` and its implementations in `passes/`.
- `TreeShade::update`, `treeShadeView(reg)`.

## Docs

- Frame: [renderer.frame](../systems/renderer.frame.md), targets [renderer.desktop](../systems/renderer.desktop.md),
  [renderer.headset](../systems/renderer.headset.md)
- Stages: [renderer.lights](../systems/renderer.lights.md), [renderer.tree_shade](../systems/renderer.tree_shade.md),
  [renderer.soil_maps](../systems/renderer.soil_maps.md), [renderer.ray_scene](../systems/renderer.ray_scene.md),
  [renderer.sun_visibility](../systems/renderer.sun_visibility.md), [renderer.probes](../systems/renderer.probes.md),
  [renderer.plant_volumes](../systems/renderer.plant_volumes.md), [renderer.model_manager](../systems/renderer.model_manager.md)
- Passes: [pass.sky](../systems/pass.sky.md), [pass.terrain](../systems/pass.terrain.md), [pass.grass](../systems/pass.grass.md),
  [pass.vegetation](../systems/pass.vegetation.md), [pass.animals](../systems/pass.animals.md), [pass.model](../systems/pass.model.md),
  [pass.ui](../systems/pass.ui.md)
- System: [Terrain](../systems/Terrain.md)
