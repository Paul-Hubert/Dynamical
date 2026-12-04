# CameraWalk

`CameraWalkSys` · [`src/view/camera_walk.cpp`](../../../src/view/camera_walk.cpp) · scope Host · renderer yes · folder [src/view](../folders/src/view/README.md)

Walks the desktop camera at eye height over the terrain along a line, by the path that best keeps clear of the trunks and of the branches at eye height: the videos of the forests (`tools/forest_video.py`) and the walk that is the reference profile (docs/profiling.md). It picks a line from open land through a forest and out again when none is given, waits until the land is loaded, can turn the camera to soil patches and herds, and can end the process at the end of the walk (docs/forest.md, docs/tautavel-walk.md).

## Behaviour

**Constructor**: reads the parameters; a line is given only when both `start` (two numbers) and `heading` (a number, degrees) are present.

**preinit**: emplaces [CameraWalk](../components/CameraWalk.md).

**init**:
1. With a `TerrainGenerator`: a `TerrainField` ground (the same densities as the renderer, meshed by marching cubes) for heights.
2. With `soil` > 0 and soil drawn (`RenderSettings::soil`, or no RenderSettings): a `SoilField` from `RenderSettings::soil_params`.
3. Without a given line and with a ground: `plan()`. Without a line after that (no `ForestField` or no candidate): starts at the camera's position, along its yaw.
4. Eye at ground + `eye_height`; `CameraWalk` start, heading, distance written; camera placed.

**plan()** (needs a `ForestField` and a `TerrainGenerator`):
1. Reads forest cover and stand on the forest lattice (`ForestField::node`) over `search + distance` around the origin, and the heightfield slope at each node.
2. Candidate lines start every 48 m within `search` of the origin, in 16 headings. A line has an open `lead` at each end (`lead` param, capped at 40 % of the distance; 0: min(45 m, 18 %)) and forest in between with 20 m margins. Rejected unless the forest part has mean cover >= 0.8 and the open ends <= 0.15.
3. Score: forest cover - 2 x open cover - densest open cover + 0.6 x the spread of stands crossed (more than one kind of forest) - 0.1 x distance from the origin / search - penalties for a mean slope over 5° and a steepest over 14°; + `soil` x `soilOn` (how many of the three soil kinds the open ends cross for at least two 3 m steps, and for how long, capped at 30 m each).
4. The best 30 (60 with `herds`) are kept; with `herds`, each gets `herdsBy`: herd homes of `HerdSys::describe` for every herd cell near the line, counted when beside it (8 m to `herds` m off the line, not in the first or last 10 m), weighted by closeness, 0.3 inside the forest; capped at 1.
5. Among those, the line with the gentlest real ground (the marching cubes surface every 4 m, 3 m to each side: penalties for mean slope over 8° and steepest over 22°) wins; a line where the ground has no top is dropped. Logs the line, and its soil and herd scores.

**tick**:
1. Not started: after more than 4 frames, once `terrainReady`, `vegetationReady`, `animalsReady` (with herds) and `lightingReady` (the same tests as captures, [Capture](../folders/src/view/README.md)), and, with a `ForestField`, every `ChunkVolume` chunk planted (`ChunkForest`, chunks being destroyed excluded): `route()`, `started` = true, `profile::message("CameraWalk : started")`.
2. Until started, after finishing, or with dt <= 0: only places the camera (so the view holds still while loading). With `herds`, also waits while animals load.
3. `DY_FRAME_NAMED("Walk")`; h = min(dt, 0.1).
4. Steering: advances along the path to the nearest point, aims at the point about 4 m further on, turns toward it with a critically damped rate (settle 0.3 s, at most 70°/s), moves `speed` x h along its direction.
5. Eye height eases to ground + `eye_height` (0.3 s); `climb` (smoothed slope of the path) drives the pitch.
6. `progress` = distance along the line. At `distance` or near the end of the path: `finished`, `profile::message("CameraWalk : finished")`, and with `exit` sets `Input::EXIT`.
7. With soil or herds: `look()`; then the camera is placed.

**route()** (once, when the walk starts): a 0.5 m grid over the line (4 m before its start to 4 m after its end, 36 m to each side). Every `Plant` of the `VegetationLibrary` at least 1.2 m tall near the corridor adds cost: a wall (2000) within the trunk radius (0.03 x height + 0.45 m), 30 to 60 inside its branches at eye height (from the species' most detailed geometry, by height bins of 0.25 m and 24 sectors, turned by the plant's yaw; read once per species, or a guess from its radius and height when the geometry cannot be read), and a falling cost 1.2 m beyond. Steep ground adds cost (from 12°, +40 past 34°). Dijkstra on 8 neighbours from the start to the far row, with a small pull back toward the line; the path is then smoothed 60 times. Fewer than three points: a straight line.

**look()**: with `herds`, the nearest herd of `HerdStats::list` within `herds` metres and not behind (bearing within 115°), yaw clamped to 85°, pitch to 0.8 m above its centre (logs each new herd). With a soil field, the soil 4 m ahead: the more it is bare (mud, stones or sand from 0.4 to 0.7), the more the camera looks down at it (at the grazing angle `atan(eye_height / 5.5)`), less when a herd is close. Both eased (critically damped, 0.4 to 0.5 s).

**place()**: camera at the walk position and eye height; yaw = direction + a sway of `sway` degrees (13 s period) faded out while looking at something; pitch = 0.6 x atan(climb) + 0.03 + a 9 s bob, blended to the look pitch; clamped to ±1 rad.

## Parameters

| Param | Default | Meaning |
|---|---|---|
| `distance` | 280 | metres walked |
| `speed` | 4 | m/s |
| `eye_height` | 1.7 | metres over the ground |
| `sway` | 8 | degrees the camera looks from side to side |
| `start` | none | [x, z] of the line, with `heading` |
| `heading` | none | degrees, 0 toward -z, 90 toward -x |
| `search` | 1200 | metres around the origin where lines are looked for |
| `lead` | 0 | metres of open land at each end; 0: 45 m, less on a short line |
| `soil` | 0 | weight of the soil patches crossed in the choice of the line; > 0 also looks down at them |
| `herds` | 0 | metres: weight herds near the line, turn to the nearest within this distance |
| `exit` | false | end the process with the walk |

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [Transform](../components/Transform.md) | read | tick | plants for the route |
| [Plant](../components/Plant.md) | read | tick | species of the plants |
| [ChunkVolume](../components/ChunkVolume.md) | read | tick | chunks to be planted |
| [ChunkForest](../components/ChunkForest.md) | read | tick | planted chunks (excluded) |
| [ChunkDestroying](../components/ChunkDestroying.md) | read | tick | excluded |
| [ChunkC](../components/ChunkC.md) | read | tick | `terrainReady` |
| [ChunkGenerated](../components/ChunkGenerated.md) | read | tick | `terrainReady` |
| [ChunkMeshPending](../components/ChunkMeshPending.md) | read | tick | `terrainReady` |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [CameraWalk](../components/CameraWalk.md) | create | preinit | |
| [CameraWalk](../components/CameraWalk.md) | write | init, tick | line, progress, started, finished |
| [Camera](../components/Camera.md) | read | init | fallback line from the spawn camera |
| [Camera](../components/Camera.md) | write | init, tick | every frame |
| [TerrainGenerator](../components/TerrainGenerator.md) | read | init, tick | `std::shared_ptr`: ground field, slopes, heights |
| [RenderSettings](../components/RenderSettings.md) | read | init | soil drawn and its parameters |
| [ForestField](../components/ForestField.md) | read | init, tick | `std::shared_ptr`, optional: plan; wait for planting |
| [HerdSys](../components/HerdSys.md) | read | init | `HerdSys*`, with herds: herd homes per cell |
| [HerdStats](../components/HerdStats.md) | read | tick | with herds: the herds to look at |
| [VegetationLibrary](../components/VegetationLibrary.md) | read | tick | species sizes and geometry |
| [VegetationStats](../components/VegetationStats.md) | read | tick | `vegetationReady` |
| [AnimalStats](../components/AnimalStats.md) | read | tick | `animalsReady` |
| [LightingStats](../components/LightingStats.md) | read | tick | `lightingReady` |
| [Input](../components/Input.md) | readwrite | tick | with exit: sets `EXIT` |

## Side effects

- Reads the vegetation library's species files and geometry (once per species on the route).
- Log lines: the line chosen and its score, its soil and herd scores, each herd turned to.
- Profiler: messages "CameraWalk : started" / "CameraWalk : finished", frames named "Walk" (`tools/profile_run.py --between ... --frame-set Walk`).
- With `exit`: the process ends after the walk (Game's loop stops on `Input::EXIT`).

## Order and dependencies

After `PlayerControl` (it overrides the camera), after `ChunkManager`, `ChunkGenerator` and `Forest` (ForestField, plants), and after `Herds` when `herds` > 0 (it reads `HerdSys*` at init). Scenes: forest_walk, forest_torch, tautavel_walk (`lead`, `soil`, `herds` from the scene variable `watch`, `exit`), tautavel_walk_torch.

## Tests

None in `tests/`. Checked by the videos (`tools/forest_video.py`) and profiles (`tools/profile_run.py`).
