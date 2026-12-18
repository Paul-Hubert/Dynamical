---
title: "RenderSettings"
kind: context
generated: tools/gen_reference.py
header: "src/logic/components/render_settings.h:13"
registered_as: ""
---
# RenderSettings

Runtime toggles and quality values of the scene passes, edited from the debug menu and set from the graphics level.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/components/render_settings.h:13`](../../../src/logic/components/render_settings.h#L13) |

## Description

Emplaced by the `Renderer` (`src/renderer/renderer.cpp:46`), which applies the `Graphics` level then the command line keys. Read by the passes and renderer helpers every frame; `textures` only when passes are made. Nested structs: `Lighting` per target (tier, traced range, sun rays, plant geometry range, shadowed torches, animals; `Lighting::of(tier)` gives Off/Low/Medium/High), `Textures` (anisotropy per pass), `Streaming` (per-frame budgets), `SoilParams`, `Vegetation`, `Grass` (shell grass look-up: tile, height map, species, wind, colours, see-through...).

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `terrain` | `bool` | true | draw the terrain pass |
| `grass` | `bool` | true | draw the grass pass |
| `grass_pass` | `bool` | false | set by GrassPass: the scene draws grass (terrain darkened under it) |
| `models` | `bool` | true |  |
| `vegetation` | `bool` | true |  |
| `animals` | `bool` | true |  |
| `tree_shade` | `float` | 0.85 | darkness under the plants (TreeShade), 0 none |
| `lighting` | `RenderSettings::Lighting[2]` | {High, Medium} | ray traced lighting per target (desktop, VR) |
| `far_plants_in_rays` | `bool` | true | far plants are boxes reading their baked volume in the rays |
| `far_plants_on_screen` | `bool` | true | and drawn from the volume instead of billboards |
| `probe_rays_per_frame` | `int` | 250000 | probe ray budget |
| `rays_per_probe` | `int` | 48 |  |
| `textures` | `RenderSettings::Textures` | grass 16, ground 8, vegetation 8, animals 8 | sampler anisotropy per pass |
| `streaming` | `RenderSettings::Streaming` | chunk_meshes 8, ray_chunks 8, plant_volume_slices 8 | work per frame: `chunk_meshes` is read by TerrainSys |
| `soil` | `bool` | true | patches of mud, stones and sand (SoilMaps) |
| `soil_params` | `SoilParams` | seed 4242, 3 octaves... | noise of the soil patches |
| `scree` | `float` | 1 | stones at the foot of the rock, 0 none |
| `relief` | `float` | 1 | depth of the soil relief, 0 flat |
| `vegetation_params` | `RenderSettings::Vegetation` | lod_bias 2, force_lod -1, normal_maps, subsurface, cull | VegetationPass |
| `grass_params` | `RenderSettings::Grass` | see header | every parameter of the grass look-up (docs/grass.md) |

## Lifecycle

Emplaced by the Renderer at construction; edited by the debug menu; lives with the registry.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [CameraWalk](../systems/CameraWalk.md), [Terrain](../systems/Terrain.md), [pass:animals](../systems/pass_animals.md), [pass:model](../systems/pass_model.md), [pass:terrain](../systems/pass_terrain.md), [pass:vegetation](../systems/pass_vegetation.md), [renderer:ClassicRender](../systems/renderer_ClassicRender.md), [renderer:Lights](../systems/renderer_Lights.md), [renderer:PlantVolumes](../systems/renderer_PlantVolumes.md), [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md), [renderer:RayScene](../systems/renderer_RayScene.md), [renderer:SoilMaps](../systems/renderer_SoilMaps.md), [renderer:TreeShade](../systems/renderer_TreeShade.md), [renderer:VRRender](../systems/renderer_VRRender.md) |
| **RW** readwrite | [DebugMenu](../systems/DebugMenu.md), [pass:grass](../systems/pass_grass.md), [renderer:Renderer](../systems/renderer_Renderer.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [CameraWalk](../systems/CameraWalk.md) | system | Host | **R** | find | `soil` and `soil_params` for the soil field. |
| [DebugMenu](../systems/DebugMenu.md) | system | Host | **RW** | get | Toggles and parameters (terrain, grass, models, soil, soil_params, scree, relief, lighting tiers, probe rays, far plants, grass_params, vegetation, vegetation_params, tree_shade, animals); `applyGraphicsPreset`. |
| [Terrain](../systems/Terrain.md) | system | Host | **R** | find | `streaming.chunk_meshes`: chunks meshed per frame |
| [pass:animals](../systems/pass_animals.md) | pass |  | **R** | find | animals, vegetation_params, lighting[target].traced_range / animals, textures.animal_anisotropy |
| [pass:grass](../systems/pass_grass.md) | pass |  | **RW** | get, find | constructor sets grass_pass = true and reads textures.grass_anisotropy; update reads grass_params.species/patch_amount/height_map; record reads grass and all grass_params |
| [pass:model](../systems/pass_model.md) | pass |  | **R** | find | models on/off |
| [pass:terrain](../systems/pass_terrain.md) | pass |  | **R** | find | terrain on/off, grass + grass_pass + grass_params.height (under_grass), scree, relief, textures.ground_anisotropy (constructor) |
| [pass:vegetation](../systems/pass_vegetation.md) | pass |  | **R** | find | vegetation on/off, vegetation_params (lod_bias, force_lod, cull, normal_maps, subsurface), far_plants_on_screen, textures.vegetation_anisotropy |
| [renderer:ClassicRender](../systems/renderer_ClassicRender.md) | renderer |  | **R** | find | tree_shade strength and lighting[Desktop] tier, through treeShadeView / lightingView |
| [renderer:Lights](../systems/renderer_Lights.md) | renderer |  | **R** | find | lightingView(): lighting[target] tier |
| [renderer:PlantVolumes](../systems/renderer_PlantVolumes.md) | renderer |  | **R** | find | streaming.plant_volume_slices |
| [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md) | renderer |  | **R** | find | rays_per_probe, probe_rays_per_frame, tree_shade (treeShadeView) |
| [renderer:RayScene](../systems/renderer_RayScene.md) | renderer |  | **R** | find | streaming.ray_chunks, lighting[].plant_geometry_range, far_plants_in_rays |
| [renderer:Renderer](../systems/renderer_Renderer.md) | renderer |  | **RW** | emplace | emplaced (kept if present), then preset and command-line overrides applied |
| [renderer:SoilMaps](../systems/renderer_SoilMaps.md) | renderer |  | **R** | find | soil, soil_params |
| [renderer:TreeShade](../systems/renderer_TreeShade.md) | renderer |  | **R** | find | treeShadeView(): tree_shade strength |
| [renderer:VRRender](../systems/renderer_VRRender.md) | renderer |  | **R** | find | through treeShadeView and lightingView(VR) |

## Side effects of those systems

### [CameraWalk](../systems/CameraWalk.md)

- Reads vegetation species definitions and geometry from disk (once per species, on the main thread, during routing).
- Logs the chosen line, soil/herd scores and herds watched.
- Profiler: `profile::message` at start and end, `DY_FRAME_NAMED("Walk")` frames, a `Route the walk` zone.
- Ends the process (through `Input::EXIT`) with `exit`.

### [DebugMenu](../systems/DebugMenu.md)

- ImGui window `Dynamical`.
- Creates torch entities and dynamic boxes with Jolt bodies on demand; destroys torch entities on demand.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

### [Terrain](../systems/Terrain.md)

- GPU allocations (VMA) and Vulkan pipeline/descriptor creation
- Records compute dispatches, buffer updates and copies into the frame's compute command buffer
- Reads `./resources/mclookup.bin` and `./resources/shaders/marchingcubes.comp.glsl.spv`
- Destroys chunk entities
- Logs `Terrain : out of chunk slots`
- Tracy zone `Mesh chunks`, GPU zone `Marching cubes`, plot `Chunks meshed`

### [pass:animals](../systems/pass_animals.md)

- Taskflow jobs reading the animal geometry and textures (AnimalLibrary directory, resources/animals)
- GPU uploads; compute dispatches (skinning) recorded in the frame's compute command buffer
- Logs loaded species, load errors, joint overflow
- Grows a GPU-only skinned vertex buffer for the shadow casters (the old one retired for NUM_FRAMES + 2 frames)
- Records indexed draws per instance and material into each target's command buffer

### [pass:grass](../systems/pass_grass.md)

- Reads or writes ./resources/grass_raycast_<kind>.bin for the ten kinds (bakes on all cores when stale; logs times and the megabytes of the textures)
- GPU uploads: ~252 MB of ray textures at construction, one height-map layer per new chunk
- Logs an error when the ray layers exceed maxImageArrayLayers, a warning for an unknown grass_kind or an unwritable file
- Records one to three `drawIndirect` per chunk with a height layer into each target's command buffer

### [pass:model](../systems/pass_model.md)

- Vulkan descriptor set allocation and image views on the main thread
- One white texture upload at construction
- Descriptor set writes (one combined image sampler per material)
- Records one indexed draw per model part per instance into each target's command buffer

### [pass:terrain](../systems/pass_terrain.md)

- Reads resources/textures/grass.png and rock.jpg (legacy array, binding 0)
- Reads resources/ground/ground.json and its textures (via libraryResourceFile)
- Reads or writes ./resources/ground_relief_<mud|stones|sand>.bin (bakes the relief when stale, CPU heavy, logs the time)
- Taskflow jobs (texture decode) during construction
- GPU uploads of textures through Transfer
- Logs a warning when the ground textures are missing or a relief file cannot be written
- Descriptor writes of the material set (bindings 0-4) at construction
- Tracy zone `Decode ground texture` per decoded image
- Records one `drawIndirect` per ready chunk into each target's command buffer

### [pass:vegetation](../systems/pass_vegetation.md)

- Taskflow jobs reading the species files and textures of resources/vegetation (VegetationLibrary directory)
- GPU uploads of geometry and textures on the main thread
- Logs each loaded species, errors for species/textures that cannot load
- Records indexed draws per instance and material, and 36-vertex volume boxes, into each target's command buffer

### [renderer:ClassicRender](../systems/renderer_ClassicRender.md)

- Acquires and presents swapchain images
- GPU timestamp queries and logs of pass times (gpu_times)
- Host readback buffer for captures
- Records the desktop command buffer every frame (scene passes, sun rays and composite with ray tracing, overlays); GPU zone `Desktop`
- Logs a warning when gpu_times is asked and the graphics queue has no timestamps

### [renderer:Lights](../systems/renderer_Lights.md)

- Writes a host-visible uniform buffer each frame

### [renderer:PlantVolumes](../systems/renderer_PlantVolumes.md)

- Compute dispatches and blits in the frame's compute command buffer
- GPU image allocations per species
- Logs each baked volume
- Records the layout transition of the three 3D images of a new volume into the transfer command buffer (`start`)
- Descriptor set allocation and storage image writes per volume

### [renderer:ProbeVolume](../systems/renderer_ProbeVolume.md)

- Compute dispatches with ray queries every frame
- GPU uploads of brick classes and the index
- GPU memory for up to 8 pages of probe textures
- Logs the number of probe pages (and MB) each time a page is created

### [renderer:RayScene](../systems/renderer_RayScene.md)

- GPU acceleration structure builds and refits recorded in the compute command buffer each frame
- GPU memory allocations (scratch, structures, geometry table, instance buffers)
- Entt signal on ChunkTriangles destruction
- Tracy GPU zones `Ray scene`, `Build bottom structures`, `Build top structure`

### [renderer:Renderer](../systems/renderer_Renderer.md)

- Creates the SDL window, Vulkan instance/device, OpenXR session
- GPU submissions every frame (transfer, compute, one graphics submit), presents the swapchain, ends the OpenXR frame
- Taskflow: two recording tasks a frame
- Waits on fences (blocks when the GPU or the monitor is slower)
- Logs an error for unknown pass names

### [renderer:SoilMaps](../systems/renderer_SoilMaps.md)

- GPU uploads of one 67² layer per baked chunk

### [renderer:TreeShade](../systems/renderer_TreeShade.md)

- GPU uploads of a 4 MB R8 image whenever the shade changes
- Entt signal handlers on Plant

### [renderer:VRRender](../systems/renderer_VRRender.md)

- OpenXR session begin/end, xrWaitFrame (blocks to the headset's pace), xrEndFrame
- Logs session events
- Profiler frame `Headset`
- Acquires, waits and releases the per-eye OpenXR swapchain images
- Records the headset command buffer (per eye) every rendered frame

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/renderer/renderer.cpp:46`](../../../src/renderer/renderer.cpp#L46) | **W** | emplaced, graphics level and command line applied |
| [`src/renderer/terrain/soil_maps.cpp:43`](../../../src/renderer/terrain/soil_maps.cpp#L43) | **R** | `soil`, `soil_params` |
| [`src/renderer/lighting/ray_scene.cpp:250`](../../../src/renderer/lighting/ray_scene.cpp#L250) | **R** | lighting tiers, streaming |
| [`src/renderer/lighting/lights.cpp:99`](../../../src/renderer/lighting/lights.cpp#L99) | **R** | lighting tiers |

