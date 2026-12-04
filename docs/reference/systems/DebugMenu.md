# DebugMenu

`DebugMenuSys` · [`src/view/systems/debug_menu.cpp`](../../../src/view/systems/debug_menu.cpp) · scope Host · renderer yes · folder [src/view/systems](../folders/src/view/systems/README.md)

The "Dynamical" ImGui window: frame time, camera position, the graphics level, and one section per part of the engine with its statistics and live settings. Almost everything it edits lives in [RenderSettings](../components/RenderSettings.md) and is read by the renderer the same frame.

## Behaviour

**preinit**, **init**, **finish**: nothing.

**tick**: one window "Dynamical", first placed at (10, 10). In order:

- **Header**: ms and fps of the frame, camera position, a help line.
- **Graphics** combo (only with a `Graphics` context variable that has presets): choosing a level sets `Graphics::current`, calls `applyGraphicsPreset(preset, RenderSettings)` and sets `Settings::view_distance`. Ray tracing and texture anisotropy are only read at start.
- **Terrain** (open): counts of `ChunkC`, `ChunkGenerated`, `ChunkReady` entities; view distance slider (256 to 2048) on `Settings`; checkboxes `terrain`, `grass`, `models`, `soil` of `RenderSettings`.
- **Soil**: `soil_params` (cover and wavelength of mud, stones, sand; octaves, gain, edge width, grass margin), `scree`, `relief`. The soil maps are baked again when these change.
- **Sky** (with a `Sky`): clock and whether sun or moon is up; sliders `time`, `day_length`, `declination`; "Torch here" creates an entity with `Transform` 1.5 m in front of the camera and a default `PointLight`; "No torches" destroys every entity with a `PointLight`; torch count.
- **Lighting** (with `LightingStats`): chunks in the rays, instances, structure size, probe bricks, plants near / far; `probe_rays_per_frame`, `rays_per_probe`, `far_plants_in_rays`, `far_plants_on_screen`; a tier combo per target (desktop, VR) that replaces `RenderSettings::lighting[target]` with `Lighting::of(tier)`.
- **Physics** (open): `PhysicsStats` when present (bodies, active, terrain cells and triangles, step and collider times); "Drop 50 boxes" spawns 50 one-metre boxes in a 5 x 5 x 2 block 15 m in front of the camera, 10 m up.
- **Grass**: every field of `RenderSettings::grass_params` that has a slider (tile size, height, layers, height map, patches, base normal, wind, curve, colours, species, shadow, canopy, silhouette, azimuth dither, top blend, noise).
- **Vegetation** (with `VegetationStats`): counts; `vegetation`, `normal_maps`, `subsurface`, `cull`, `tree_shade`, `lod_bias`, `force_lod`.
- **Animals** (with `AnimalStats`): counts, `HerdStats` when present; `RenderSettings::animals`; "One walk for all": emplaces `GaitStyleOverride` the first time this section is drawn, and edits its `on` and the 13 sliders of its `GaitStyle`.
- **VR** (open): without an enabled `VRInput`, "No OpenXR headset (vr_mode=...)"; else session state, play area position, and a button that sets `Input::VR_RIG` (PlayerControl moves the play area on the next tick).

## Parameters

None.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [ChunkC](../components/ChunkC.md) | read | tick | count |
| [ChunkGenerated](../components/ChunkGenerated.md) | read | tick | count |
| [ChunkReady](../components/ChunkReady.md) | read | tick | count |
| [PointLight](../components/PointLight.md) | read, create, destroy | tick | count, torch here, no torches |
| [Transform](../components/Transform.md) | create | tick | torch; dropped boxes |
| [ModelRenderable](../components/ModelRenderable.md) | create | tick | dropped boxes (`spawnBox`) |
| [RigidBody](../components/RigidBody.md) | create | tick | dropped boxes (`spawnBox`) |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [Settings](../components/Settings.md) | readwrite | tick | view distance, vr_mode shown |
| [RenderSettings](../components/RenderSettings.md) | readwrite | tick | every toggle and slider |
| [Camera](../components/Camera.md) | read | tick | position shown, where torches and boxes go |
| [Graphics](../components/Graphics.md) | readwrite | tick | optional: current level |
| [Sky](../components/Sky.md) | readwrite | tick | optional: time, day length, season |
| [LightingStats](../components/LightingStats.md) | read | tick | optional |
| [PhysicsStats](../components/PhysicsStats.md) | read | tick | optional |
| [VegetationStats](../components/VegetationStats.md) | read | tick | optional |
| [AnimalStats](../components/AnimalStats.md) | read | tick | optional |
| [HerdStats](../components/HerdStats.md) | read | tick | optional |
| [GaitStyleOverride](../components/GaitStyleOverride.md) | create, readwrite | tick | one walk style for all animals |
| [VRInput](../components/VRInput.md) | read | tick | optional: headset state |
| [VRRig](../components/VRRig.md) | read | tick | play area shown |
| [Input](../components/Input.md) | readwrite | tick | sets `VR_RIG` |

`Settings`, `RenderSettings` and `Camera` are required (`get`).

## Side effects

- ImGui window "Dynamical".
- Creates torch entities and 50 dynamic boxes per press; destroys every `PointLight` entity on "No torches".
- Changing soil or grass map parameters makes `SoilMaps` and `GrassPass` bake the per-chunk maps again; changing `view_distance` changes the chunks streamed.

## Order and dependencies

After `UI` (ImGui frame) and `PlayerControl` (the camera). `SphereView` collapses its window on first use (sphere_view, sphere_view_heuristic, wheel_view, vr_roller). Scenes: every scene that includes `common/desktop.json`.

## Tests

`tests/unit/base_scene.cpp` (T2.4 order). Capture `tests/capture/base_interactive.capture.json` clicks its Grass checkbox (shot `interactive_grass_off`).
