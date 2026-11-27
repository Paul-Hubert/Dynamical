# src/renderer/passes

The scene passes (`ScenePass`). The `Renderer` always creates `SkyPass` first, then the passes the scene's
`renderer.passes` lists, in that order (usually terrain, grass, vegetation, animals, model, ui). Each builds one
pipeline per target; `update()` runs on the main thread before recording, `record()` runs concurrently for the desktop
and the headset and only reads the registry through a `const entt::registry&`.

## Files

| File | What |
|---|---|
| `sky_pass.h`, `sky_pass.cpp` | `SkyPass` (`Sky`): fullscreen sky, sun and moon discs, stars |
| `terrain_pass.h`, `terrain_pass.cpp` | `TerrainPass` (`Terrain`): chunks with soil layers, rock, relief; ground textures and relief bakes; `terrainVertexBindings/Attributes` |
| `grass_pass.h`, `grass_pass.cpp` | `GrassPass` (`Grass`): baked grass rays of ten kinds, species noise, per-chunk grass top height maps, the shell drawn up to three times with the stencil |
| `vegetation_pass.h`, `vegetation_pass.cpp` | `VegetationPass` (`Vegetation`): SpeedTree species loaded on first use, LOD and culling per target, far plants from baked volumes, species meshes for the rays |
| `animal_pass.h`, `animal_pass.cpp` | `AnimalPass` (`Animals`): skinned animals, joint buffer per frame, compute skinning of shadow casters (`RayAnimals`) |
| `model_pass.h`, `model_pass.cpp` | `ModelPass` (`Model`): glTF instances, material sets, models for the rays |
| `ui_pass.h`, `ui_pass.cpp` | `UIPass` (`UI`): Dear ImGui draw data, desktop overlay |

## Docs

[pass.sky](../systems/pass.sky.md), [pass.terrain](../systems/pass.terrain.md), [pass.grass](../systems/pass.grass.md),
[pass.vegetation](../systems/pass.vegetation.md), [pass.animals](../systems/pass.animals.md),
[pass.model](../systems/pass.model.md), [pass.ui](../systems/pass.ui.md)
