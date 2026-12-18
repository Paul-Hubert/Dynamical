---
title: "pass:animals"
kind: pass
generated: tools/gen_reference.py
class: "AnimalPass"
scope: ""
---
# pass:animals

Draws every Transform + Animal + AnimalPose entity as a skinned mesh of the animal library (joint matrices in one storage buffer a frame), and with ray tracing skins the nearest animals for the shadow rays (RayAnimals).

| | |
|---|---|
| Kind | pass |
| Class | `AnimalPass` |
| Needs renderer | yes |
| Sources | [`src/renderer/passes/animal_pass.h:29`](../../../src/renderer/passes/animal_pass.h#L29), [`src/renderer/passes/animal_pass.cpp:48`](../../../src/renderer/passes/animal_pass.cpp#L48), [`src/renderer/passes/animal_pass.cpp:305`](../../../src/renderer/passes/animal_pass.cpp#L305), [`src/renderer/passes/animal_pass.cpp:542`](../../../src/renderer/passes/animal_pass.cpp#L542) |

## Functionality

Listed as `"animals"` in `renderer.passes`.

**Construction** (src/renderer/passes/animal_pass.cpp:48): storages `Animal`, `AnimalPose`, `Transform`; emplaces `AnimalStats`; `animalLibrary(reg)` (emplaces and reads `AnimalLibrary` when absent) sizes the species table. Per frame in flight a host-visible storage buffer of `max_joints` (65536) matrices bound as set 2. With ray tracing it emplaces `RayAnimals` and builds the compute pipeline `animal_skin.rt.comp.glsl`.

**Loading** (`request`, line 148): the species definition comes from `AnimalLibrary::species(i)` (loads skeleton and clips on the main thread if needed); the geometry and textures are read on a `tf::Executor::silent_async` job (at most `max_jobs` in flight). `finishJob` (line 210) uploads textures and buffers, builds material sets, computes the bounding sphere, and with ray tracing builds the shadow level (the second LOD) as a separate index buffer relative to its first vertex.

**update()** (line 305, main thread): finishes jobs, rewrites `AnimalStats`, reads `RenderSettings` (`animals`, `vegetation_params.lod_bias/force_lod/cull/normal_maps`, `lighting[target].traced_range` and `.animals`). Eyes as in the vegetation pass (desktop `Camera` with cone culling; headset from `VRRig` + `VRInput::head`). For each `Transform` + `Animal` + `AnimalPose` whose species is ready and whose `pose.skin` matches the skeleton, per active target it culls, picks the LOD by projected height, copies `AnimalPose::skin` into the frame's joint buffer once (stops with a warning past 65536 joints) and lists an instance. Animals within 1.2 x the traced range of a viewer become shadow casters; the nearest `lighting[].animals` of them are skinned by compute dispatches (`Skin animals for the rays` GPU zone) into a shared buffer, and `RayAnimals::animals` is rewritten with entity, vertex range, shadow indices, matrix and colour for `RayScene`.

**record()** (line 542): binds the view set and the frame's joint set, then per instance species buffers, pipeline (two-sided for alpha-tested or two-sided materials), material set, push constants (model, tint + height, alpha cutoff, normal map flag, first joint) and draws indexed.

## Lifecycle

### `update`

Main thread, may write: finishes jobs, writes AnimalStats and the joint buffer, records skinning dispatches into the compute command buffer, rewrites RayAnimals (line 305).

### `record`

Reads its instance lists and RenderSettings (line 542). Runs concurrently on two taskflow workers, once for the desktop target and once for the headset target (`Renderer::render`, src/renderer/renderer.cpp:229), inside the active render pass with viewport and scissor set; it only reads shared state through a `const entt::registry&`.

### `construct`

Storages, emplaces AnimalStats (and RayAnimals with ray tracing), loads AnimalLibrary, joint buffers, skin compute pipeline (src/renderer/passes/animal_pass.cpp:48).

### `createPipeline`

Per target: `animal.vert.glsl` + `sceneFragmentShader("animal")`, one- and two-sided (line 122).

### `destroy`

Waits for jobs; with ray tracing waits idle and erases RayAnimals; destroys pipelines and Vulkan objects.

## Expected behaviour

- An animal is drawn only when its species is loaded and its AnimalPose::skin has one matrix per joint of the skeleton.
- At most 65536 joint matrices a frame: beyond that animals are skipped and a warning is logged.
- RayAnimals lists only the frame's nearest casters within 1.2 x traced range, at most RenderSettings::lighting[].animals.
- RenderSettings::animals false: nothing drawn (species still load).

## Ordering

Needs `AnimalPose` written by `AnimalAnimation` / `AnimalGait` in the systems' tick (before `Renderer::render`). Its `update()` runs before `RayScene::update` in the same frame, which reads `RayAnimals` (compute dispatches are recorded before the ray scene build). Scenes: forest_herds, tautavel_walk_torch, forest_herds_watch, animals_test, player_horse, player_deer, animals_gait, tautavel_walk.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Animal`](../components/Animal.md) | **R** (read) | view | species index |
| [`AnimalPose`](../components/AnimalPose.md) | **R** (read) | view | skin matrices copied to the joint buffer |
| [`Transform`](../components/Transform.md) | **R** (read) | view | position, rotation, scale.y, matrix |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`AnimalLibrary`](../components/AnimalLibrary.md) | **RW** (readwrite) | find, emplace, get | animalLibrary(reg) emplaces it; species(i) loads a species definition lazily; directory for the workers |
| [`AnimalStats`](../components/AnimalStats.md) | **W** (write) | emplace, get | rewritten every update: animals, drawn, triangles, joints, species_loaded/loading |
| [`RenderSettings`](../components/RenderSettings.md) | **R** (read) | find | animals, vegetation_params, lighting[target].traced_range / animals, textures.animal_anisotropy |
| [`Camera`](../components/Camera.md) | **R** (read) | find | desktop eye |
| [`VRInput`](../components/VRInput.md) | **R** (read) | find | session_running, head pose |
| [`VRRig`](../components/VRRig.md) | **R** (read) | find | headset eye in the world |
| [`RayAnimals`](../components/RayAnimals.md) | **W** (write) | emplace, find, erase | with ray tracing: emplaced at construction, cleared and refilled every update, erased in the destructor |
| [`Executor`](../components/Executor.md) | **R** (read) | get | loading jobs |

## Side effects

- Taskflow jobs reading the animal geometry and textures (AnimalLibrary directory, resources/animals)
- GPU uploads; compute dispatches (skinning) recorded in the frame's compute command buffer
- Logs loaded species, load errors, joint overflow
- Grows a GPU-only skinned vertex buffer for the shadow casters (the old one retired for NUM_FRAMES + 2 frames)
- Records indexed draws per instance and material into each target's command buffer

## Tests

- ANIMAL.* tests/unit/animals.cpp
- LIGHT.* tests/unit/lighting.cpp

## See also

- [docs/animals.md](../../animals.md)
- [docs/lighting.md](../../lighting.md)

