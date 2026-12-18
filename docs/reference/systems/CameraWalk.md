---
title: "CameraWalk"
kind: system
generated: tools/gen_reference.py
class: "CameraWalkSys"
scope: "Host"
---
# CameraWalk

Walks the desktop camera at eye height along a chosen line through forests (and past soil patches and herds), routed around trunks and low branches, once the land, plants, animals and lighting are loaded; publishes progress in `CameraWalk`.

| | |
|---|---|
| Kind | system |
| Class | `CameraWalkSys` |
| Scope | Host |
| Needs renderer | yes |
| Sources | [`src/view/camera_walk.h:23`](../../../src/view/camera_walk.h#L23), [`src/view/camera_walk.h:47`](../../../src/view/camera_walk.h#L47), [`src/view/camera_walk.cpp:49`](../../../src/view/camera_walk.cpp#L49), [`src/view/camera_walk.cpp:321`](../../../src/view/camera_walk.cpp#L321), [`src/view/camera_walk.cpp:543`](../../../src/view/camera_walk.cpp#L543) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `distance` | float | 280 | Length of the walk (m). |
| `speed` | float | 4 | Walking speed (m/s). |
| `eye_height` | float | 1.7 | Eye height above the ground (m). |
| `sway` | float | 8 | Side-to-side look amplitude (degrees). |
| `start` | [x, z] | none | Start of the line; with `heading` disables planning. |
| `heading` | float (degrees) | none | Direction of the line, 0 toward -Z, 90 toward -X. |
| `search` | float | 1200 | Radius around the origin searched by the planner (m). |
| `lead` | float | 0 | Metres of open land at each end of the line; 0: min(45, 0.18 * distance). |
| `soil` | float | 0 | Weight of the soil patches crossed in the line score; > 0 also looks down at them. |
| `herds` | float | 0 | Metres: the line is picked for herds this close to it, and the camera turns to the nearest within that distance. |
| `exit` | bool | false | End the process when the walk finishes (profiles). |

## Functionality

Drives the videos and the reference profile of the forests (`forest_walk`, `forest_torch`, `tautavel_walk`, `tautavel_walk_torch`; `tools/forest_video.py`, `tools/profile_run.py`).

**preinit** emplaces the `CameraWalk` context variable (`camera_walk.cpp:68`).

**init** (`camera_walk.cpp:321`): builds a `TerrainField` ground (the generator's densities meshed with `MarchingCubes`, the same surface the renderer draws) when a `std::shared_ptr<TerrainGenerator>` exists. With `soil` > 0 and `RenderSettings::soil` on (or no `RenderSettings`), builds a `SoilField` from `RenderSettings::soil_params`. If no line was given (`start` + `heading`), `plan()` picks one; if still none, the line starts at the camera and follows its yaw. The eye starts `eye_height` above the ground at the start; `CameraWalk::start/heading/distance` are written and the camera placed.

**plan** (`camera_walk.cpp:124`, needs `ForestField` and `TerrainGenerator`): samples forest cover and stand on the `ForestField` lattice and the heightfield slope over a square of `search + distance`; tries lines from a 48 m grid within `search` of the origin in 16 headings. A line must be open (mean cover <= 0.15) over its first and last `lead` metres (`lead` param, else min(45, 0.18 * distance), capped at 0.4 * distance) and forest (mean cover >= 0.8) in between; its score favours dense forest, open ends, varied stands, closeness to the origin and gentle slopes, plus `soil * soilOn(...)` (the share of mud/stones/sand its open ends cross). The best 30 (60 with `herds`) get `herdsBy(...)` (herds whose home cell, from `HerdSys::describe`, lies 8..`herds` m to the side and inside the line) and a check on the real meshed ground (`GroundField::top` every 4 m, 3 m to each side: mean and worst slope); the best is logged.

**tick** (`camera_walk.cpp:543`): waits (re-placing the camera) until more than 4 frames have passed, `terrainReady`, `vegetationReady`, `animalsReady` (when `herds` > 0) and `lightingReady` (`view/capture.cpp`), and, with a forest, no `ChunkVolume` without `ChunkForest` (excluding `ChunkDestroying`). Then `route()` runs once, `CameraWalk::started` is set and the profiler message `CameraWalk : started` is posted.

**route** (`camera_walk.cpp:392`): a 0.5 m grid over a corridor 72 m wide along the line. Each `Plant` (with `Transform`) of the `VegetationLibrary` taller than 1.2 m near the corridor stamps a cost: a wall (2000) inside its trunk radius (0.03 * height + 0.45), 30..60 inside its branches at eye height (per 15 deg sector, measured once per species from the vertices of its most detailed LOD, `reach()`, which loads the species' geometry from disk; a size-based guess when that fails), a falling cost within 1.2 m beyond. Steep ground adds cost (from 12 deg, +40 above 34 deg). Dijkstra from the start to the far end (8-neighbour, a small pull back to the line), then 60 smoothing passes.

Nothing moves (the camera is only re-placed) before the start, after the end, on a frame with dt <= 0, or, with `herds`, while animal species are still loading mid-walk (`animalsReady`), as a capture waits for them. Each walking frame (dt capped at 0.1 s, `DY_FRAME_NAMED("Walk")`): steers toward the path point 4 m ahead with a critically damped turn (settle 0.3 s, rate <= 70 deg/s), moves at `speed`, follows the ground height with a 0.3 s lag (`GroundField::below` near the eye, else `top`, else `TerrainGenerator::surfaceHeight`), smooths the climb for the pitch. With `soil` or `herds`, `look()` turns the camera toward the nearest herd within `herds` m and within 115 deg of the heading (from `HerdStats::list`, logging the herd once) and/or down toward bare soil 4 m ahead, critically damped. `place()` writes the camera: yaw = direction + side-to-side sway (`sway` deg, 13 s period) or the look yaw; pitch from the climb, a 9 s bob, or the look pitch. When progress reaches `distance` or the path end, `finished` is set, `CameraWalk : finished` is posted and, with `exit`, `Input::EXIT` is set (the process ends).

## Lifecycle

### `preinit`

Emplaces `CameraWalk`.

### `init`

Ground/soil fields, picks the line (plan), places the camera.

### `tick`

Waits for loading, routes once, walks the camera along the path, looks at herds/soil, finishes (optionally exits).

## Expected behaviour

- The camera does not move along the line until terrain, vegetation, (animals,) lighting and forest planting are done; frame n of two runs of the same walk is the same view.
- `CameraWalk::progress` is the distance along the line from `start` in `heading`; `finished` once it reaches `distance` or the path ends.
- With `exit` the process exits at the end of the walk.
- Profiler messages `CameraWalk : started` / `CameraWalk : finished` bracket the walk (docs/profiling.md).
- With `herds` > 0 the walk pauses wherever it is while animal species load (herds stream in along the way).

## Ordering

After `PlayerControl` (which it overrides) and, with `herds`, after `Herds` (it reads `HerdSys*` and `HerdStats`). After `Forest`/terrain systems in the scene lists of `forest_walk`, `forest_torch`, `tautavel_walk`, `tautavel_walk_torch`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Transform`](../components/Transform.md) | **R** (read) | view | Plants' positions, rotations (yaw) and scales for routing. |
| [`Plant`](../components/Plant.md) | **R** (read) | view | Species of each plant for routing. |
| [`ChunkVolume`](../components/ChunkVolume.md) | **R** (read) | view | Chunks still waiting to be planted (excluded: `ChunkForest`, `ChunkDestroying`). |
| [`ChunkForest`](../components/ChunkForest.md) | **R** (read) | view | Exclude filter: planted chunks. |
| [`ChunkDestroying`](../components/ChunkDestroying.md) | **R** (read) | view | Exclude filter (also in `terrainReady`). |
| [`ChunkC`](../components/ChunkC.md) | **R** (read) | view | Through `terrainReady`: chunks not yet generated. |
| [`ChunkGenerated`](../components/ChunkGenerated.md) | **R** (read) | view | Through `terrainReady` (exclude filter). |
| [`ChunkMeshPending`](../components/ChunkMeshPending.md) | **R** (read) | view | Through `terrainReady`: chunks waiting for meshing. |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`CameraWalk`](../components/CameraWalk.md) | **RW** (readwrite) | emplace, get | start, heading, distance (init); started, progress, finished (tick). |
| [`Camera`](../components/Camera.md) | **RW** (readwrite) | get | Read for the default line at init; position/yaw/pitch written every tick. |
| [`TerrainGenerator`](../components/TerrainGenerator.md) | **R** (read) | find | `std::shared_ptr<TerrainGenerator>`: ground field, heightfield for planning, fallback height. |
| [`ForestField`](../components/ForestField.md) | **R** (read) | find | `std::shared_ptr<ForestField>`: cover and stand lattice for planning; whether to wait for planting. |
| [`RenderSettings`](../components/RenderSettings.md) | **R** (read) | find | `soil` and `soil_params` for the soil field. |
| [`VegetationLibrary`](../components/VegetationLibrary.md) | **R** (read) | find | Species sizes; `loadSpecies`/`loadGeometry` for branch reach. |
| [`HerdSys`](../components/HerdSys.md) | **R** (read) | find | `HerdSys*` context variable: `def()` (kinds, cell size) and `describe(cell)` for herd homes. |
| [`HerdStats`](../components/HerdStats.md) | **R** (read) | find | Live herds (`list`: centre, cell, kind, animals) to look at. |
| [`VegetationStats`](../components/VegetationStats.md) | **R** (read) | find | Through `vegetationReady`. |
| [`AnimalStats`](../components/AnimalStats.md) | **R** (read) | find | Through `animalsReady`. |
| [`LightingStats`](../components/LightingStats.md) | **R** (read) | find | Through `lightingReady` (`settled()`). |
| [`Input`](../components/Input.md) | **W** (write) | find | Sets `EXIT` at the end when `exit` is true. |

## Side effects

- Reads vegetation species definitions and geometry from disk (once per species, on the main thread, during routing).
- Logs the chosen line, soil/herd scores and herds watched.
- Profiler: `profile::message` at start and end, `DY_FRAME_NAMED("Walk")` frames, a `Route the walk` zone.
- Ends the process (through `Input::EXIT`) with `exit`.

## Scenes

| Scene | Lane |
|---|---|
| `forest_torch` | host.pre |
| `forest_walk` | host.pre |
| `tautavel_walk` | host.pre |
| `tautavel_walk_torch` | host.pre |

## Tests

- `FOREST.*` (`tests/unit/forest.cpp`) cover the forest; the walk itself is exercised by `tools/forest_video.py` and `tools/profile_run.py`.

## See also

- [docs/forest.md](../../forest.md)
- [docs/tautavel-walk.md](../../tautavel-walk.md)
- [docs/profiling.md](../../profiling.md)

