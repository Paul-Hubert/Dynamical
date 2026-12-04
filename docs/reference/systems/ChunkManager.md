# ChunkManager

`ChunkManagerSys` · [`src/logic/systems/chunk_systems.cpp`](../../../src/logic/systems/chunk_systems.cpp) · scope Host · renderer no · folder [src/logic/systems](../folders/src/logic/systems/README.md)

Streams the marching cubes world: it keeps one chunk entity for every chunk whose centre is within the view distance of a viewer (the desktop camera, and the VR rig while a headset session runs), and tags the ones that fell out of range for destruction. It creates the [ChunkMap](../components/ChunkMap.md) that maps chunk coordinates to entities.

## Behaviour

**preinit** emplaces an empty [ChunkMap](../components/ChunkMap.md).

**tick**

1. Reads the view distance from [Settings](../components/Settings.md) (`view_distance`), or `Settings::default_view_distance` (768 world units) when there is no `Settings` (headless runs, tests).
2. Gathers the load centres: the [Camera](../components/Camera.md) position when the context has one, and the [VRRig](../components/VRRig.md) position when both `VRInput` and `VRRig` exist and `VRInput::session_running` is true. With no centre the tick returns and nothing changes.
3. **Unload**: for every entry of the map, if the squared distance from the chunk centre (`ChunkC::center()`, origin + 128 m) to the nearest centre is beyond `view_distance + chunk::length` (256 m of hysteresis, so chunks on the edge do not flicker), the entity gets a [ChunkDestroying](../components/ChunkDestroying.md) tag (`emplace_or_replace`) and is erased from the map. The entity itself is not destroyed here.
4. **Load**: around each centre, every chunk coordinate in a cube of `ceil(view_distance / 256)` chunks in each direction that is not already in the map and whose centre lies within `view_distance` of some centre gets a new entity with a [ChunkC](../components/ChunkC.md), inserted into the map.

A chunk is 64 cubes of 4 m, 256 m a side (`chunk::length`). With the default 768 m that is a 7 x 7 x 7 cube of candidates per centre, cut to a sphere.

Edge cases: a chunk dropped from the map and then needed again before the renderer destroyed it gets a second, new entity (the old one stays tagged). Without the renderer's `Terrain` system nothing ever destroys tagged chunks.

## Parameters

None.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [ChunkC](../components/ChunkC.md) | create, read | tick | one entity per new chunk; centres of loaded chunks for unloading |
| [ChunkDestroying](../components/ChunkDestroying.md) | create | tick | tags chunks out of range |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [ChunkMap](../components/ChunkMap.md) | create | preinit | emplaced empty |
| [ChunkMap](../components/ChunkMap.md) | readwrite | tick | inserts new chunks, erases unloaded ones |
| [Settings](../components/Settings.md) | read | tick | `view_distance` (optional) |
| [Camera](../components/Camera.md) | read | tick | load centre (optional) |
| [VRInput](../components/VRInput.md) | read | tick | `session_running` (optional) |
| [VRRig](../components/VRRig.md) | read | tick | load centre while a session runs (optional) |

## Side effects

- Creates one entity per new chunk.
- Never destroys entities: the renderer's `Terrain` system (`src/renderer/terrain/terrain_sys.cpp`) destroys `ChunkDestroying` chunks once they are no longer `ChunkGenerating` and the GPU is done with them.

## Order and dependencies

- Runs in the host's pre list after the systems that move the viewers (`PlayerControl`, `VRControl`, `CameraWalk`, `PlayerViewpoint` writes `Camera`), and before [ChunkGenerator](ChunkGenerator.md), which generates what this system creates.
- [TerrainColliders](TerrainColliders.md) looks chunks up in the `ChunkMap` to reuse their densities.
- Scenes: `base` and every scene drawn with the terrain: `animal_terrain_view`, `animals_gait`, `animals_test`, `forest`, `forest_herds`, `forest_herds_watch`, `forest_torch`, `forest_walk`, `ik_walk_terrain`, `player_fps`, `player_horse`, `player_vr`, `sphere_view`, `sphere_view_heuristic`, `tautavel_walk`, `tautavel_walk_torch`, `vegetation_test`, `vr_roller`, `walker_demo_terrain_view`, `walker_terrain_view`, `wheel_view`.

## Tests

- `T2.4 base system list` in `tests/unit/base_scene.cpp` checks its place in the base scene.
- Indirectly every capture of a terrain scene (`tests/capture/base*.capture.json`, `grass*.capture.json`, `lighting*.capture.json`, `player_*.capture.json`).
