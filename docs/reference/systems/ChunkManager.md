---
title: "ChunkManager"
kind: system
generated: tools/gen_reference.py
class: "ChunkManagerSys"
scope: "Host"
---
# ChunkManager
Streams marching cubes chunk entities in and out around the desktop camera and the VR rig.
| | |
|---|---|
| Kind | system |
| Class | `ChunkManagerSys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/logic/systems/chunk_systems.h:17`](../../../src/logic/systems/chunk_systems.h#L17), [`src/logic/systems/chunk_systems.cpp:22`](../../../src/logic/systems/chunk_systems.cpp#L22), [`src/logic/systems/chunk_systems.cpp:35`](../../../src/logic/systems/chunk_systems.cpp#L35), [`src/logic/systems/chunk_systems.cpp:39`](../../../src/logic/systems/chunk_systems.cpp#L39) |

## Functionality

The chunk streamer of the marching cubes world. A chunk is a cube of `chunk::length` = 256 world units (64 marching cubes of 4 units, `src/logic/terrain/chunk.h:16`) identified by its integer chunk coordinates; each loaded chunk is one entity holding a `ChunkC` and registered in the `ChunkMap` context variable (coordinates to entity).

Every tick it gathers the *load centres* (`loadCenters`, `src/logic/systems/chunk_systems.cpp:22`): the position of the desktop `Camera` context variable when there is one, and the position of the `VRRig` when a `VRInput` says the OpenXR session is running. With no centre (no camera yet, headless) it does nothing. The view distance is `Settings::view_distance` when the `Settings` context variable exists (only in `dynamical`; set from the graphics level or `view_distance=`), else `Settings::default_view_distance` (768).

**Unloading** comes first, with hysteresis: every chunk of the map whose centre is farther than `view_distance + chunk::length` from all centres gets the `ChunkDestroying` tag and is erased from `ChunkMap`. The entity is not destroyed here: `TerrainSys` ("Terrain") destroys it later, once no worker generates it (`ChunkGenerating` absent) and its GPU slot can be recycled.

**Loading**: for each centre, every chunk coordinate in a cube of `ceil(view_distance / 256)` chunks around the centre's chunk whose centre lies within `view_distance` (a sphere) and that is not in the map yet gets a new entity with only `ChunkC(pos)`, added to the map. Everything else (densities, mesh, plants) is added by later systems reacting to the tags: `ChunkGenerator` picks up chunks without `ChunkGenerated`/`ChunkGenerating`.

## Lifecycle

### `preinit`

Emplaces the `ChunkMap` context variable (empty).

### `tick`

Tags chunks beyond view distance + one chunk with `ChunkDestroying` (and drops them from the map), creates `ChunkC` entities for missing chunks within view distance of each load centre.

## Expected behaviour

- After a tick with a camera, every chunk whose centre is within `view_distance` of the camera (or of the running VR rig) is in `ChunkMap` with a `ChunkC` entity.
- A chunk is only marked `ChunkDestroying` when it is farther than `view_distance + 256` from every centre, so chunks on the edge do not flicker in and out.
- `ChunkMap` never contains a chunk tagged `ChunkDestroying` by this system.
- Without a `Camera` context variable and without a running VR session nothing is loaded or unloaded.
- Chunks are loaded in all three dimensions (also above and below the camera).

## Ordering

Host pre tick. In the scenes it comes right after `Sky` and before `ChunkGenerator` (which generates the chunks it created), and before `Forest`/`VegetationScatter`; `Terrain` (post) destroys what it tagged. The camera it streams around is written by `PlayerControl`, `CameraWalk`, `PlayerViewpoint` etc. earlier in the frame or the previous frame. Used in every scene with terrain: `base`, `forest`, `forest_walk`, `forest_torch`, `forest_herds`, `forest_herds_watch`, `tautavel_walk`, `tautavel_walk_torch`, `vegetation_test`, `animals_test`, `animals_gait`, `ik_walk_terrain`, `player_fps`, `player_vr`, `player_horse`, `sphere_view`, `sphere_view_heuristic`, `vr_roller`, `wheel_view`, `walker_terrain_view`, `walker_demo_terrain_view`, `animal_terrain_view`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`ChunkC`](../components/ChunkC.md) | **RW** (readwrite) | emplace, get, create_entity | creates one entity with `ChunkC(pos)` per missing chunk; reads `center()` of loaded chunks to decide unloading |
| [`ChunkDestroying`](../components/ChunkDestroying.md) | **W** (write) | emplace_or_replace | tag put on chunks out of range; `TerrainSys` destroys them |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`ChunkMap`](../components/ChunkMap.md) | **RW** (readwrite) | emplace, get | emplaced in preinit; chunks added on creation, erased when tagged for destruction |
| [`Settings`](../components/Settings.md) | **R** (read) | find | `view_distance` (only in `dynamical`); default 768 otherwise |
| [`Camera`](../components/Camera.md) | **R** (read) | find | `position`: first load centre |
| [`VRInput`](../components/VRInput.md) | **R** (read) | find | `session_running`: whether the VR rig is a load centre |
| [`VRRig`](../components/VRRig.md) | **R** (read) | find | `position`: second load centre while a VR session runs |

## Side effects

- Creates chunk entities (`ChunkC`) every frame as the viewers move
- Marks far chunks for destruction (destroyed by `Terrain`)

## Scenes

| Scene | Lane |
|---|---|
| `animal_terrain_view` | host.pre |
| `animals_gait` | host.pre |
| `animals_test` | host.pre |
| `base` | host.pre |
| `forest` | host.pre |
| `forest_herds` | host.pre |
| `forest_herds_watch` | host.pre |
| `forest_torch` | host.pre |
| `forest_walk` | host.pre |
| `ik_walk_terrain` | host.pre |
| `player_fps` | host.pre |
| `player_horse` | host.pre |
| `player_vr` | host.pre |
| `sphere_view` | host.pre |
| `sphere_view_heuristic` | host.pre |
| `tautavel_walk` | host.pre |
| `tautavel_walk_torch` | host.pre |
| `vegetation_test` | host.pre |
| `vr_roller` | host.pre |
| `walker_demo_terrain_view` | host.pre |
| `walker_terrain_view` | host.pre |
| `wheel_view` | host.pre |

## Tests

- tests/unit/base_scene.cpp (T2.4 base system list)
- tests/capture/base.capture.json
- tests/golden/base_probe.csv

## See also

- [CLAUDE.md (Terrain)](../../../CLAUDE.md (Terrain))
- [docs/ground.md](../../../docs/ground.md)

