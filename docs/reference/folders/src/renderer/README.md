# src/renderer

The Vulkan renderer: the context (device, queues, OpenXR), the two render targets (desktop window and headset), the scene passes they both record, the ray traced lighting, and the one system that lives here, [Terrain](../../../systems/Terrain.md) (marching cubes on the GPU).

The renderer is not a system. `Game` (`src/view/game.cpp`) creates one `Renderer` from the scene's `renderer` block (`passes`, `vr`), then calls `prepare()` before the systems tick and `render()` after them. Everything here reads the ECS through the registry the `Renderer` was given; see the `consumers` of [`_data/renderer.json`](../../../_data/renderer.json) for the exact access of each object.

## Files

| File | What it is |
|---|---|
| [`renderer.h`](../../../../../src/renderer/renderer.h), [`renderer.cpp`](../../../../../src/renderer/renderer.cpp) | `Renderer`: owns `Context`, `Lights`, `RayScene`, `ProbeVolume`, `PlantVolumes`, `TreeShade`, `SoilMaps`, `ClassicRender`, `VRRender` and the passes; the frame (below); captures |
| [`scene_pass.h`](../../../../../src/renderer/scene_pass.h) | `ScenePass` interface (`createPipeline` per target, `update` on the main thread, `record` concurrent), `RenderTarget`, `RenderView`, `PassZones` (profiler names) |
| [`view_ubo.h`](../../../../../src/renderer/view_ubo.h) | `ViewUBO`: set 0 binding 0 of every scene pipeline (view-projection, eye position + time, tree shade, previous frame's view, lighting tier) |
| [`tree_shade.h`](../../../../../src/renderer/tree_shade.h), [`tree_shade.cpp`](../../../../../src/renderer/tree_shade.cpp) | `TreeShade`: crown shadows of the `Plant` entities on a 2048 m wrapping R8 map, set 0 binding 1; `treeShadeView()` |

## Subfolders

| Folder | Content |
|---|---|
| [context](context/README.md) | `Context`: OpenXR, SDL window, Vulkan instance and device, VMA, transfer and compute queues, swapchain, GPU profiler, ray tracing support; the set 0 layout |
| [classic_render](classic_render/README.md) | the desktop render target |
| [vr_render](vr_render/README.md) | the headset render target and `VRActions` (writes `VRInput`) |
| [passes](passes/README.md) | the scene passes: sky, terrain, grass, models, vegetation, animals, UI |
| [lighting](lighting/README.md) | lights UBO, ray scene, probes, plant volumes, the sun's visibility |
| [terrain](terrain/README.md) | `TerrainSys` (the [Terrain](../../../systems/Terrain.md) system), soil maps, per-chunk map layers |
| [model](model/README.md) | glTF loading, `ModelC`, `ModelManager` |
| [util](util/README.md) | pipelines, textures, VMA wrappers, Vulkan and OpenXR helpers |
| [shaders](shaders/README.md) | GLSL sources, compiled to SPIR-V by the build |

## The frame

```
Game loop                 Renderer
---------                 --------
renderer->prepare()       frame_index = (frame_index + 1) % 3
                          wait the fence of that frame            (the GPU is done with its buffers)
                          ClassicRender::prepare : acquire the swapchain image (not when the window is hidden)
                          VRRender::prepare      : OpenXR events, xrWaitFrame, xrBeginFrame, VRActions::sync (VRInput)
systems pre_tick
systems post_tick         TerrainSys::tick records marching cubes into the compute command buffer
renderer->render()        transfer.check, gpu_profile.beginFrame
                          Lights::update, TreeShade::update, SoilMaps::update
                          each pass' update(frame_index)                     main thread, registry writable
                          PlantVolumes::prepare, RayScene::update,           ray tracing only, record into
                          ProbeVolume::update, PlantVolumes::update          the compute command buffer
                          submit transfer  (signals transfer_semaphore)      if it has work
                          submit compute   (waits transfer, signals compute) if it has work
                          ClassicRender::updateView, VRRender::acquire + updateView (ViewUBOs, view sets)
                          record desktop and VR command buffers in parallel  (taskflow, const registry)
                          one graphics submit: both command buffers, waits compute + desktop acquire,
                                               signals present, fence of the frame
                          VRRender::endFrame (xrEndFrame), ClassicRender::present
```

- **Three frames in flight** (`NUM_FRAMES`, `context/num_frames.h`). Buffers written by the CPU each frame (view UBOs, lights, joint matrices, UI vertices, instance buffers of the top level structure) exist once per frame in flight. Resources replaced while frames may still read them are kept `NUM_FRAMES + 1` frames (chunk slots, tree shade images, map layers, acceleration structures).
- **Transfer -> compute -> graphics**: each stage waits on the semaphore of the one before only if that one had work. Uploads (`Transfer::createImage`, `createBuffer`, `updateImage`) made during `update()` are therefore visible to this frame's draws. Compute holds, in recording order: marching cubes (`TerrainSys`, post tick), the skinning of shadow-casting animals (`AnimalPass::update`), the acceleration structure builds (`RayScene`), the probes (`ProbeVolume`), plant volume bakes (`PlantVolumes`).
- **Two targets, recorded concurrently.** `ClassicRender` and `VRRender` each have their own render pass, framebuffers, command buffers, descriptor pools and `ViewUBO`s (one per eye in VR). Both call `record()` of the same `ScenePass` objects on two taskflow workers: `record()` must only read shared state (`const entt::registry&`), and anything per frame is prepared in `update()`. A pass that does not support a target (`UIPass`: desktop only) is skipped there. VR is only recorded when an OpenXR session runs and the runtime wants pixels.
- **With ray tracing** (`ctx.device.ray.enabled()`), the scene passes draw into the render pass of `SunVisibility` (two colour attachments: colour and sun, plus depth with stencil), then the target traces the sun rays, resolves them over time and composites into the image it shows; overlay passes (`ScenePass::overlay()`: the UI) draw after, in the final render pass. Without it they draw straight into the swapchain render pass.
- **Captures**: `Renderer::requestCapture()` before `render()` makes `ClassicRender` copy the swapchain image to host memory at the end of its command buffer; `takeCapture()` waits the frame fence and returns RGB.

## Passes

Listed by the scene's `renderer.passes` (`"terrain"`, `"grass"`, `"model"`, `"vegetation"`, `"animals"`, `"ui"`), in draw order; `SkyPass` is always first. Details in [passes](passes/README.md).

| Pass (`name()`) | Scene name | Draws |
|---|---|---|
| `SkyPass` (Sky) | always | the sky, sun and moon discs, stars: one fullscreen triangle |
| `TerrainPass` (Terrain) | `terrain` | the marching cubes chunks: earth, soil patches with relief, rock on steep faces |
| `GrassPass` (Grass) | `grass` | the chunks again as a shell at the top of the grass, looked up in baked rays |
| `VegetationPass` (Vegetation) | `vegetation` | `Transform` + `Plant` entities: SpeedTree levels, billboards, baked volumes far away |
| `AnimalPass` (Animals) | `animals` | `Transform` + `Animal` + `AnimalPose`: skinned meshes |
| `ModelPass` (Models) | `model` | `Transform` + `ModelRenderable`: glTF meshes |
| `UIPass` (UI) | `ui` | Dear ImGui, desktop only, overlay |

## Descriptor set conventions

**Set 0 of every scene pipeline is the view set** (`Context::view_layout`, visible to vertex, fragment and compute stages). One per frame on desktop, one per frame and eye in VR, and one per frame for the probe and plant-volume compute passes (`ProbeVolume`). Binding 0 is written once when the set is made; `Context::writeViewSet` writes the others (the static ones only the first time, the arrays only for their new elements).

| Binding | Content | Owner |
|---|---|---|
| 0 | `ViewUBO` (`view_ubo.h`) | the target (`ClassicRender`, `VRRender`), `ProbeVolume` for its own sets |
| 1 | tree shade map (R8, repeat) | `TreeShade` (image replaced when plants change) |
| 2 | soil maps (RGBA8 2D array, a layer per chunk) | `SoilMaps` |
| 3 | `LightsUBO` of the frame | `Lights` |
| 4 | top level acceleration structure | `RayScene` (ray tracing only) |
| 5 | geometry table (storage buffer) | `RayScene` |
| 6 | up to 512 textures for alpha-tested hits (partially bound) | `RayMeshes` (filled by `VegetationPass`) |
| 7 | probe index (R16 3D, wraps) | `ProbeVolume` |
| 8 | 3 probe light textures per page, up to 16 pages (partially bound) | `ProbeVolume` |
| 9 | probe sun / sky visibility per page (partially bound) | `ProbeVolume` |
| 10, 11, 12 | plant volumes: density, colour, normal, up to 128 each (partially bound) | `PlantVolumes` |

Set 1 and above belong to each pass: terrain materials (5 samplers), grass rays and maps (11 samplers), model material (1), vegetation material (4), animal material (2) and set 2 the joint matrices of the frame. Per-draw data goes in push constants (chunk origin and map layers for terrain and grass, the model matrix for the others).

Scene fragment shaders are compiled twice (`<name>.frag.glsl.spv` and `.rt.spv` with `-DRAY_TRACING`); `sceneFragmentShader()` (`util/pipeline.h`) picks one.

## Systems and components defined here

- System: [Terrain](../../../systems/Terrain.md) (`TerrainSys`, `terrain/terrain_sys.cpp`).
- Components: [ChunkGPU](../../../components/ChunkGPU.md), [ChunkReady](../../../components/ChunkReady.md), [ChunkTriangles](../../../components/ChunkTriangles.md), [ChunkLit](../../../components/ChunkLit.md), [PlantInRays](../../../components/PlantInRays.md), [PlantRayTransforms](../../../components/PlantRayTransforms.md), [ModelC](../../../components/ModelC.md).
- Context variables: [Context*](../../../components/Context.md), [TerrainBuffers](../../../components/TerrainBuffers.md), [SoilLayers](../../../components/SoilLayers.md), [RayMeshes](../../../components/RayMeshes.md), [RayBake](../../../components/RayBake.md), [RayPlantMeshes](../../../components/RayPlantMeshes.md), [PlantVolumeSet](../../../components/PlantVolumeSet.md), [RayAnimals](../../../components/RayAnimals.md), [ModelManager](../../../components/ModelManager.md).
- Context variables made here but defined elsewhere: `RenderSettings` (Renderer), `VRRig` (VRRender), `VRInput` (VRActions), `LightingStats` (RayScene), `VegetationStats` (VegetationPass), `AnimalStats` (AnimalPass), `Sky` (Lights, when the scene has none).

## Around it

- `src/view/game.cpp` drives it; `src/view/systems/ui.cpp` begins the ImGui frame that `UIPass` ends; `src/view` systems read `VRInput` and use `ModelManager`.
- `src/logic/terrain` makes the chunk entities and their volumes (`ChunkManager`, `ChunkGenerator`), `logic/terrain/soil.*` the soil field, `logic/grass` the baked grass rays, `logic/lighting/probes.*` the probe layout, `logic/sky` the sun, `logic/vegetation` and `logic/animals` the libraries.
- Design docs: [lighting](../../../../lighting.md), [ground](../../../../ground.md), [ground relief](../../../../ground-relief.md), [grass](../../../../grass.md), [vegetation](../../../../vegetation.md), [forest](../../../../forest.md), [animals](../../../../animals.md), [graphics levels](../../../../graphics.md), [profiling](../../../../profiling.md).
