# CameraWalk

| | |
|---|---|
| Class | `dy::CameraWalkSys` (`src/view/camera_walk.h`, `src/view/camera_walk.cpp`) |
| Registered | `src/view/register_view.cpp` — scope Host, needs renderer yes |
| Params | `distance` (float, 280 m): length of the walk; `speed` (4 m/s); `eye_height` (1.7 m); `sway` (8°: side to side look); `start` ([x, z]) with `heading` (degrees, 0 toward -z, 90 toward -x): the line, both or neither; `search` (1200 m): radius searched for a line; `lead` (0: open land at each end, 0 means min(45, 0.18 distance), else min(lead, 0.4 distance)); `soil` (0: weight of the bare soil the ends cross in the line's score, and look at it); `herds` (0 m: weight the line by herds within this distance and turn to the nearest); `exit` (false: end the process when the walk ends) |
| Runs | host pre, after `PlayerControl` (overrides it), after `Forest` and, with `herds`, after `Herds`; scenes `forest_walk`, `forest_torch`, `tautavel_walk`, `tautavel_walk_torch` |

## Purpose

Walks the desktop camera at eye height along a line over the terrain, by a path that keeps clear of trunks and of
branches at eye height, for videos of the forests (`tools/forest_video.py`) and the reference profile
(`tools/profile_run.py --between "CameraWalk : started" "CameraWalk : finished"`). Waits for the land, the plants, the
herds and the lighting to be loaded, so frame n of two renders is the same view.

## Behaviour

- **Constructor**: reads the params; `start` + `heading` (as degrees) set `has_line`.
- **preinit**: `reg.ctx().emplace<CameraWalk>()`.
- **init**:
  1. With a `TerrainGenerator`, `ground = TerrainField(generator, MarchingCubes)` (the surface the renderer meshes).
  2. With `soil > 0` and soil drawn (`RenderSettings::soil`, or no `RenderSettings`): a `SoilField` of
     `RenderSettings::soil_params`.
  3. Without a line, `plan()` (needs the `std::shared_ptr<ForestField>` and the generator; else no line):
     - Forest cover and stand on the `ForestField::node` lattice and heightfield slopes over `search + distance`.
     - Candidate lines every 48 m within `search`, 16 headings: kept when the forest part (beyond `lead + 20`) has mean
       cover ≥ 0.8 and the open ends ≤ 0.15. Score: forest − 2 open − densest open + 0.6 x stand spread − distance from
       the origin / search − slope penalties; `+ soil * soilOn()` (share of the three soil kinds crossed in the ends).
     - Best 30 (60 with herds); with herds `+ herdsBy()` (herds whose `HerdSys::describe` home lies 8 m..`herds` to the
       side, 10 m in from the ends, ends weigh more). Then the real ground (`TerrainField::top` every 4 m, 3 m to each
       side) penalises mean slope over 8° and steepest over 22°; a line off the ground is skipped.
     - Logs the line ("CameraWalk : from ... heading ... degrees") and, with soil or herds, what it crosses.
  4. Still no line: straight ahead from the spawn camera (`Camera` position and yaw).
  5. Eye height from the ground at the start; writes `CameraWalk::start`, `heading`, `distance`; `place()`.
- **tick**:
  1. `frames++`. Not started: after 4 frames, when `terrainReady`, `vegetationReady`, `animalsReady` (with herds) and
     `lightingReady` (`src/view/capture.cpp`), and when no `ChunkVolume` chunk lacks `ChunkForest` (unless no
     `ForestField`): `route()`, `started = true`, `profile::message("CameraWalk : started")`.
     - `route()`: a 0.5 m grid over a corridor of ±36 m along the line (4 m before the start). Each `Plant` with
       `Transform` taller than 1.2 m near the corridor (species from `VegetationLibrary`): a wall (cost 2000) inside its
       trunk radius `0.03 tall + 0.45`, cost 30..60 inside its branches at eye height (from the geometry of its first
       LOD, binned by height and 24 directions and turned by the plant's yaw, read once a species with
       `VegetationLibrary::loadSpecies` / `loadGeometry`; without geometry a guess from the crown size), a falling cost
       1.2 m beyond. Slopes over 12° (heights every 2 m) cost more, over 34° much more. Dijkstra (8 neighbours, a small
       pull back to the line) from the start to the far end, then 60 smoothing passes. Fewer than 3 cells: straight line.
  2. Not started, finished or `dt <= 0`: `place()` and return. With herds, also waits while `!animalsReady`.
  3. `DY_FRAME_NAMED("Walk")`. `h = min(dt, 0.1)`.
  4. Advances `path_at` to the nearest point; steers toward the point about 4 m ahead with a critically damped turn
     (settle 0.3 s, at most 70°/s); moves `speed * h` along the direction.
  5. Eye height follows the ground (`TerrainField::below` from 6 m above, else `top`, else the heightfield) with a
     0.3 s exponential; `climb` (smoothed slope) for the pitch.
  6. `CameraWalk::progress` = distance along the line; at `distance` or near the path end: `finished = true`,
     `profile::message("CameraWalk : finished")`, and with `exit` sets `Input::on[EXIT]` (the main loop stops).
  7. With soil or herds, `look(h)`: the nearest herd of `HerdStats::list` within `herds`, not behind (±115°) — turns to
     it (yaw ±85°) and logs it once per herd; bare soil 4 m ahead (>0.5) pulls the view down to the ground 5.5 m ahead,
     less when a herd is close; critically damped.
  8. `place()`: `Camera::position` = (x, eye height, z); yaw = direction + sway `sin(2πt/13)` (blended to the look);
     pitch = `0.6 atan(climb) + 0.03 + 0.05 sin(2πt/9)` blended to the look pitch, clamped ±1.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `CameraWalk` | context | RW | `ctx().emplace` in preinit, `ctx().get` |
| `Camera` | context | RW | `ctx().get`: spawn read in init, written every tick |
| `TerrainGenerator` | context | R | `ctx().find<std::shared_ptr<TerrainGenerator>>()` |
| `ForestField` | context | R | `ctx().find<std::shared_ptr<ForestField>>()` |
| `RenderSettings` | context | R | `ctx().find`: `soil`, `soil_params` |
| `HerdSys` | context | R | `ctx().find<HerdSys*>()`: `def()`, `describe()` |
| `HerdStats` | context | R | `ctx().find`: herds near the camera |
| `VegetationLibrary` | context | R | `ctx().find`: species sizes and geometry |
| `Transform` | component | R | `view<const Transform, const Plant>` |
| `Plant` | component | R | same view |
| `ChunkVolume` | component | R | `view` excluding `ChunkForest`, `ChunkDestroying` |
| `ChunkForest` | component | R | exclude |
| `ChunkDestroying` | tag | R | exclude; also in `terrainReady` |
| `ChunkC` | component | R | `terrainReady` view |
| `ChunkGenerated` | tag | R | `terrainReady` exclude |
| `ChunkMeshPending` | tag | R | `terrainReady` view |
| `VegetationStats` | context | R | `vegetationReady` |
| `AnimalStats` | context | R | `animalsReady` |
| `LightingStats` | context | R | `lightingReady` |
| `Input` | context | W | `ctx().find`: `on[EXIT]` with `exit` |

## Side effects

- Reads vegetation geometry files once per species (`VegetationLibrary::loadGeometry`).
- Logs the chosen line and herds; Tracy messages "CameraWalk : started" / "finished", frame set "Walk", zone "Route the walk".
- With `exit`, ends the process at the end of the walk.

## Interactions

- `Forest` plants each chunk (`ChunkForest`), `Herds` registers `HerdSys*` and fills `HerdStats`; both before it.
- Captures (`Capture::due`) wait on the same readiness tests, so a capture sequence starts with the walk.

## Tests and scenes

No unit test of the system; `FOREST.*` (`tests/unit/forest.cpp`) cover the `ForestField` it plans on. Videos:
`tools/forest_video.py`, profile: `tools/profile_run.py` (docs/profiling.md).
