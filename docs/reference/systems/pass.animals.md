# pass.animals

| | |
|---|---|
| Class | `dy::AnimalPass` (`src/renderer/passes/animal_pass.h`, `src/renderer/passes/animal_pass.cpp`) |
| Registered | not a system: created by the `Renderer` when the scene's `renderer.passes` lists `"animals"`; pass name `Animals` — scope Pass |
| Params | none (reads `RenderSettings`) |
| Runs | `update()` on the main thread in `Renderer::render()` before `RayScene::update` (which reads `RayAnimals`); `record()` on both targets in parallel |

## Purpose

Draws every entity with `Transform`, `Animal` and `AnimalPose`: the skinned meshes of the animal library
(`resources/animals/`, four joints a vertex), the skinning matrices of the frame in one storage buffer (set 2). With
ray tracing, the animals nearest to a viewer are also skinned by a compute shader into a buffer that `RayScene` builds
their shadow structures from (`RayAnimals`).

## Behaviour

**Constructor**: creates the `Animal`, `AnimalPose`, `Transform` storages, emplaces `AnimalStats`; sampler with
`textures.animal_anisotropy`; per frame a host-visible storage buffer of `max_joints` (65536) matrices and its set.
With ray tracing: emplaces `RayAnimals` and builds the `animal_skin.rt.comp.glsl` compute pipeline.

**request / finishJob**: as the vegetation pass (at most 6 jobs, `silent_async` on the `tf::Executor`, definition from
`AnimalLibrary::species(index)`, textures decoded on the worker, Vulkan on the main thread). With ray tracing,
`finishJob` also makes the shadow index buffer of the second level (the first when there is one), its vertex range and
a shadow colour (0.3 x the first material's tint).

**update** (main thread)
1. Stores the frame index, clears the instance lists, finishes jobs, resets `AnimalStats` and counts species.
2. Settings: `animals` (draw), `vegetation_params.lod_bias`, `force_lod`, `cull`.
3. Eyes from `Camera` and, with a running session, `VRRig` + `VRInput::head`.
4. With ray tracing: shadow range = max over active targets of `lighting[t].traced_range * 1.2`, at most
   max `lighting[t].animals` casters (range 0 when none).
5. For each `Transform + Animal + AnimalPose`: requests unloaded species, skips not ready ones or poses whose skin size
   differs from the skeleton; per eye culls on the bounding sphere, picks a level by screen height; copies the
   pose's skin matrices once into the frame's joint buffer (stops with `full` past 65536); adds an instance per target.
   Animals within the shadow range get their joints copied too and become casters.
6. With `RayAnimals`: clears its list, keeps the nearest `shadow_most` casters, grows the skinned buffer (4 floats a
   vertex, old ones kept `NUM_FRAMES + 2` frames), records one skin dispatch per caster in the compute command buffer
   (GPU zone `Skin animals for the rays`) and lists each in `RayAnimals::animals`.
7. Logs a warning when full; sorts instances; counts desktop drawn and triangles.

**record** (const registry): binds the view set and the frame's joint set; per instance binds the species buffers and
draws each material's part (one- or two-sided pipeline, normal maps per `vegetation_params.normal_maps`).

**Destructor**: with ray tracing waits for the device and erases `RayAnimals`.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Transform` | component | R | const view |
| `Animal` | component | R | const view |
| `AnimalPose` | component | R | const view |
| `AnimalLibrary` | context | R | get |
| `Executor` | context | R | get |
| `AnimalStats` | context | W | emplace, reset |
| `RenderSettings` | context | R | find |
| `Camera` | context | R | find |
| `VRInput` | context | R | find |
| `VRRig` | context | R | find |
| `RayAnimals` | context | W | emplace, rewritten every update, erase |

## Side effects

- Worker tasks reading `resources/animals/`; GPU uploads; compute dispatches with ray tracing.
- Logs: species loaded, errors, the joint overflow warning.

## Interactions

- `AnimalAnimation` / `AnimalGait` (and the agent views) write `AnimalPose` before.
- `renderer.ray_scene` reads `RayAnimals` the same frame: the skin dispatches are recorded before its builds.

## Tests and scenes

`ANIMAL.*` (`tests/unit/animals.cpp`) covers the library and poses; capture `lighting_animals.capture.json`.
