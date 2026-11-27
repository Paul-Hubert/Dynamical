# DebugMenu

| | |
|---|---|
| Class | `dy::DebugMenuSys` (`src/view/systems/system_list.h` via `DEFINE_SYSTEM`, `src/view/systems/debug_menu.cpp`) |
| Registered | `src/view/register_view.cpp` — scope Host, needs renderer yes |
| Params | none |
| Runs | host pre, after `UI` (in `common/desktop.json`, so in nearly every viewer scene) |

## Purpose

The "Dynamical" ImGui window: frame time and camera position, the graphics level, and live controls and statistics
for terrain, soil, sky and torches, lighting, physics, grass, vegetation, animals and VR. Most widgets write
`RenderSettings` (read by the renderer the same frame) or `Settings`.

## Behaviour

- **preinit**, **init**, **finish**: empty.
- **tick**: one window "Dynamical" (placed at (10, 10) on first use). Each section:
  - Header: `dt` in ms / fps, `Camera::position`, a help line.
  - **Graphics** combo, when the `Graphics` context variable has presets: selecting one sets `Graphics::current`,
    calls `applyGraphicsPreset(preset, RenderSettings)` and sets `Settings::view_distance`. Ray tracing and texture
    anisotropy only change at start-up (`graphics=` on the command line).
  - **Terrain**: counts of `ChunkC`, `ChunkGenerated`, `ChunkReady` (views), `Settings::view_distance` slider
    (256..2048), checkboxes `RenderSettings::terrain`, `grass`, `models`, `soil`.
  - **Soil**: `RenderSettings::soil_params` (cover and wavelength of mud, stones, sand; octaves, gain, edge width,
    grass margin), `scree`, `relief`. Soil maps are baked again by `SoilMaps` when these change.
  - **Sky** (with a `Sky` context variable): the time and whether the sun is up (`skyLight`), sliders `Sky::time`,
    `day_length`, `declination`; "Torch here" creates an entity with `Transform` 1.5 m in front of the camera and a
    default `PointLight`; "No torches" destroys every `PointLight` entity; the torch count.
  - **Lighting** (with `LightingStats`): structure and probe counts, `RenderSettings::probe_rays_per_frame`,
    `rays_per_probe`, `far_plants_in_rays`, `far_plants_on_screen`, and a tier combo per target that replaces
    `RenderSettings::lighting[target]` with `Lighting::of(tier)`.
  - **Physics**: `PhysicsStats` counts and timings when present; "Drop 50 boxes" calls `spawnBox` 50 times in a 5 x 5 x 2
    block 15 m in front of the camera.
  - **Grass**: every field of `RenderSettings::grass_params` (tile size, height, layers, height map, patches, wind,
    colour, species, shadow, silhouette, dither, noise...). The header id is `Grass##settings` so it does not clash
    with the Grass checkbox.
  - **Vegetation** (with `VegetationStats`): counts, `RenderSettings::vegetation`, `vegetation_params`
    (normal maps, subsurface, cull, LOD bias, force LOD), `tree_shade`.
  - **Animals** (with `AnimalStats`): counts, `HerdStats` counts when present, `RenderSettings::animals`. It creates the
    `GaitStyleOverride` context variable if missing (every frame the section is open: `emplace` once) and exposes
    `on` and the 13 `GaitStyle` sliders: one procedural walk style for every animal (`AnimalGait` reads it).
  - **VR**: without `VRInput` or `!enabled`, the `Settings::vr_mode` text; otherwise session state, `VRRig::position`,
    and a button that sets `Input::on[VR_RIG]` (handled by `PlayerControl` next frame).

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Settings` | context | RW | `ctx().get`: `view_distance` (slider, preset), `vr_mode` (read) |
| `RenderSettings` | context | RW | `ctx().get`: most widgets |
| `Camera` | context | R | `ctx().get`: position, forward |
| `Graphics` | context | RW | `ctx().find`: presets, `current` |
| `ChunkC` | component | R | `view` size |
| `ChunkGenerated` | tag | R | `view` size |
| `ChunkReady` | tag | R | `view` size |
| `Sky` | context | RW | `ctx().find`: time, day_length, declination |
| `PointLight` | component | RW | `view` (count, destroy all), `emplace` |
| `Transform` | component | W | `emplace` on torches; through `spawnBox` |
| `LightingStats` | context | R | `ctx().find` |
| `PhysicsStats` | context | R | `ctx().find` |
| `VegetationStats` | context | R | `ctx().find` |
| `AnimalStats` | context | R | `ctx().find` |
| `HerdStats` | context | R | `ctx().find` |
| `GaitStyleOverride` | context | RW | `ctx().find` / `emplace` / `get` |
| `VRInput` | context | R | `ctx().find` |
| `VRRig` | context | R | `ctx().get` (only with an enabled headset) |
| `Input` | context | W | `ctx().get`: sets `on[VR_RIG]` from the button |
| `ModelManager` | context | RW | through `spawnBox` |
| `ModelC` | component | W | made by `ModelManager::load` on first use |
| `ModelRenderable` | component | W | through `spawnBox` |
| `RigidBody` | component | W | through `spawnBox` |

## Side effects

- Creates torch entities and box entities on button presses; destroys every `PointLight` entity on "No torches".
- One ImGui window. `SphereView` collapses it on first use.

## Interactions

- `ChunkManager` reads `Settings::view_distance`; the renderer, `SoilMaps`, `GrassPass` and the lighting read the
  `RenderSettings` written here; `AnimalGait` reads `GaitStyleOverride`; `Torch` animates `PointLight` entities.

## Tests and scenes

"P1 check: scripted input flies the camera, throws a box and toggles the grass" clicks the Grass checkbox
(`tests/capture/base_interactive.capture.json`). The `Graphics` presets themselves are tested by `GRAPHICS.*`
(`tests/unit/graphics.cpp`), not through this menu.
