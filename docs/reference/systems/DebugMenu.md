---
title: "DebugMenu"
kind: system
generated: tools/gen_reference.py
class: "DebugMenuSys"
scope: "Host"
---
# DebugMenu

The `Dynamical` ImGui window: frame time, camera, graphics level, terrain/soil/sky/lighting/physics/grass/vegetation/animal statistics and live settings, VR state.

| | |
|---|---|
| Kind | system |
| Class | `DebugMenuSys` |
| Scope | Host |
| Needs renderer | yes |
| Sources | [`src/view/systems/system_list.h:39`](../../../src/view/systems/system_list.h#L39), [`src/view/systems/debug_menu.cpp:35`](../../../src/view/systems/debug_menu.cpp#L35) |

## Functionality

Every `tick` (`debug_menu.cpp:35`) draws one ImGui window, `Dynamical`, placed at (10, 10) on first use. It reads `Settings`, `RenderSettings` and `Camera` (all required) and the optional statistics context variables, and edits settings in place, so changes take effect on the following frames. Sections:

- **Header**: frame time and fps, camera position, a controls hint.
- **Graphics** combo (`debug_menu.cpp:50`, when `Graphics` has presets): selecting a level sets `Graphics::current`, applies it to `RenderSettings` with `applyGraphicsPreset` and sets `Settings::view_distance`. Ray tracing and texture anisotropy are only read at startup.
- **Terrain** (`:64`): counts of `ChunkC` (loaded), `ChunkGenerated`, `ChunkReady` (meshed) entities; `Settings::view_distance` slider (256..2048); checkboxes `RenderSettings::terrain`, `grass`, `models`, `soil`.
- **Soil** (`:80`): `RenderSettings::soil_params` (cover and wavelength of mud/stones/sand, octaves, gain, edge width, grass margin), `scree`, `relief` (soil maps re-bake when these change).
- **Sky** (`:96`, when `Sky` exists): time of day, day length, season (`declination`), whether the sun or moon is up (`skyLight`); **Torch here** creates an entity with `Transform` 1.5 m in front of the camera and a default `PointLight`; **No torches** destroys every entity with a `PointLight`; torch count.
- **Lighting** (`:120`, when `LightingStats` exists): chunks/instances/structure memory, bricks and probes, plants near/far; sliders `probe_rays_per_frame`, `rays_per_probe`, checkboxes `far_plants_in_rays`, `far_plants_on_screen`; a tier combo per target (`RenderSettings::lighting[0..1] = Lighting::of(tier)`).
- **Physics** (`:144`): `PhysicsStats` (bodies, terrain cells/triangles, step and collider times) when present; **Drop 50 boxes** calls `spawnBox` 50 times 15 m in front of the camera.
- **Grass** (`:160`): every field of `RenderSettings::grass_params` that is tunable (tile size, height, layers, height map noise, patch, normals, wind, curve, colours, species size/shade/overlap, shadow, canopy, silhouette, azimuth dither, top blend, noise).
- **Vegetation** (`:195`, when `VegetationStats` exists): counts, `RenderSettings::vegetation`, `vegetation_params` (normal maps, subsurface, cull, LOD bias, forced LOD), `tree_shade`.
- **Animals** (`:213`, when `AnimalStats` exists): counts, `HerdStats` when present, `RenderSettings::animals`; it emplaces `GaitStyleOverride` the first time the section is shown, and **One walk for all** edits `GaitStyleOverride::on` and its `GaitStyle` (planted feet, stride, step height, clearance, soft ground, crouch, spread, bend, head lead, bank), which the procedural walk uses for every animal.
- **VR** (`:245`): headset state from `VRInput`, play area position (`VRRig`), and a button that sets `Input::VR_RIG` (PlayerControl moves the rig on the next tick).

## Lifecycle

### `tick`

Draws the `Dynamical` window and applies the edits to the settings context variables.

## Expected behaviour

- Edits apply immediately to `RenderSettings`/`Settings`/`Sky`/`GaitStyleOverride`; nothing is saved by this system.
- Requires `Settings`, `RenderSettings` and `Camera` in the context (crashes otherwise); every other section is skipped when its context variable is missing.

## Ordering

After `PlayerControl` (needs `Camera`) and `UI` (ImGui frame). In every desktop scene: `common/desktop.json` lists `Input`, `UI`, `PlayerControl`, `DebugMenu` in `host.pre`, so it is in `base`, `forest`, `forest_walk`, `forest_torch`, `tautavel_walk`, `tautavel_walk_torch`, `forest_herds`, `forest_herds_watch`, `vegetation_test`, `animals_test`, `animals_gait`, `player_fps`, `player_vr`, `player_horse`, `player_deer`, `ik_walk_slope`, `ik_walk_terrain`, the `*_view` scenes (`walker_view`, `walker_terrain_view`, `walker_demo_terrain_view`, `animal_view`, `animal_terrain_view`, `animal_demo_view`, `sandbox_view`, `sphere_view`, `sphere_view_heuristic`, `wheel_view`, `devita_view`, `test_boxes_view`), `rig_anim` and `vr_roller`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`ChunkC`](../components/ChunkC.md) | **R** (read) | view | Count of loaded chunks. |
| [`ChunkGenerated`](../components/ChunkGenerated.md) | **R** (read) | view | Count of generated chunks. |
| [`ChunkReady`](../components/ChunkReady.md) | **R** (read) | view | Count of meshed chunks. |
| [`PointLight`](../components/PointLight.md) | **RW** (readwrite) | view, emplace, destroy_entity | Counted; a torch is created by the button; all torch entities destroyed by the other. |
| [`Transform`](../components/Transform.md) | **W** (write) | emplace | Position of a new torch; boxes from `spawnBox`. |
| [`ModelRenderable`](../components/ModelRenderable.md) | **W** (write) | emplace | Boxes dropped through `spawnBox`. |
| [`RigidBody`](../components/RigidBody.md) | **W** (write) | emplace | Boxes dropped through `spawnBox`. |
| [`ModelC`](../components/ModelC.md) | **W** (write) | create_entity, emplace | Through `ModelManager::load`: the first load of `box.gltf` creates the model entity holding its `ModelC` (GPU buffers uploaded). |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Settings`](../components/Settings.md) | **RW** (readwrite) | get | `view_distance` slider and preset; `vr_mode` shown. |
| [`RenderSettings`](../components/RenderSettings.md) | **RW** (readwrite) | get | Toggles and parameters (terrain, grass, models, soil, soil_params, scree, relief, lighting tiers, probe rays, far plants, grass_params, vegetation, vegetation_params, tree_shade, animals); `applyGraphicsPreset`. |
| [`Camera`](../components/Camera.md) | **R** (read) | get | Position shown; where torches and dropped boxes go. |
| [`Graphics`](../components/Graphics.md) | **RW** (readwrite) | find | Presets listed; `current` set on selection. |
| [`Sky`](../components/Sky.md) | **RW** (readwrite) | find | `time`, `day_length`, `declination` sliders; `skyLight` read. |
| [`LightingStats`](../components/LightingStats.md) | **R** (read) | find | Ray tracing statistics. |
| [`PhysicsStats`](../components/PhysicsStats.md) | **R** (read) | find | Physics statistics. |
| [`VegetationStats`](../components/VegetationStats.md) | **R** (read) | find | Vegetation statistics. |
| [`AnimalStats`](../components/AnimalStats.md) | **R** (read) | find | Animal statistics. |
| [`HerdStats`](../components/HerdStats.md) | **R** (read) | find | Herd statistics. |
| [`GaitStyleOverride`](../components/GaitStyleOverride.md) | **RW** (readwrite) | find, emplace, get | Emplaced on first display of the Animals section; `on` and `style` edited. |
| [`VRInput`](../components/VRInput.md) | **R** (read) | find | Headset state. |
| [`VRRig`](../components/VRRig.md) | **R** (read) | get | Play area position shown. |
| [`Input`](../components/Input.md) | **W** (write) | get | Sets the `VR_RIG` bit from the button. |
| [`ModelManager`](../components/ModelManager.md) | **RW** (readwrite) | get | Through `spawnBox` (box model); `load` adds the model to its cache on first use. |

## Side effects

- ImGui window `Dynamical`.
- Creates torch entities and dynamic boxes with Jolt bodies on demand; destroys torch entities on demand.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

## Scenes

| Scene | Lane |
|---|---|
| `animal_demo_view` | host.pre |
| `animal_terrain_view` | host.pre |
| `animal_view` | host.pre |
| `animals_gait` | host.pre |
| `animals_test` | host.pre |
| `base` | host.pre |
| `devita_view` | host.pre |
| `forest` | host.pre |
| `forest_herds` | host.pre |
| `forest_herds_watch` | host.pre |
| `forest_torch` | host.pre |
| `forest_walk` | host.pre |
| `ik_walk_slope` | host.pre |
| `ik_walk_terrain` | host.pre |
| `player_deer` | host.pre |
| `player_fps` | host.pre |
| `player_horse` | host.pre |
| `player_vr` | host.pre |
| `rig_anim` | host.pre |
| `sandbox_view` | host.pre |
| `sphere_view` | host.pre |
| `sphere_view_heuristic` | host.pre |
| `tautavel_walk` | host.pre |
| `tautavel_walk_torch` | host.pre |
| `test_boxes_view` | host.pre |
| `vegetation_test` | host.pre |
| `vr_roller` | host.pre |
| `walker_demo_terrain_view` | host.pre |
| `walker_terrain_view` | host.pre |
| `walker_view` | host.pre |
| `wheel_view` | host.pre |

## Tests

- Base system list `T2.4` (`tests/unit/base_scene.cpp`)

## See also

- [docs/graphics.md](../../graphics.md)
- [docs/lighting.md](../../lighting.md)
- [docs/ground.md](../../ground.md)
- [docs/grass.md](../../grass.md)
- [docs/vegetation.md](../../vegetation.md)
- [docs/animals.md](../../animals.md)

