# GaitRoutes

`GaitRoutesSys` · [`src/logic/agents/walk_routes.cpp`](../../../src/logic/agents/walk_routes.cpp) · scope World · renderer no · folder [src/logic/agents](../folders/src/logic/agents/README.md)

The recording episodes of the kinematic walk (walker_demo_gait, walker_demo_terrain; docs/physical-agents/reports/terrain-walker.md). Each episode walks a fresh route drawn in the [`WalkRoutes`](../components/WalkRoutes.md) slope band. It starts from a stand and is not recorded during a warm-up. Then a fixed number of decisions is recorded at the commanded speed, as GAIL demonstrations for the physical walker.

## Behaviour

**Construction.** Reads `warmup`, `jitter` (at least 0) and `decisions` (at least 1) from the system's params.

**tick**, every physics tick, first in the fixed list after `AgentFactory` and `GroundPlane`, before `GaitBase`:
1. Returns when there is no `HumanBot` or it is not built. `ensureRig` finds the rig entity (the first `HumanBotSpawn`) and puts a `Rig` and a spawn `RigPose` on it when it has none; with no rig it returns. Its [`GaitRoute`](../components/GaitRoute.md) is `get_or_emplace`d.
2. A new route starts on the first tick (`episode == 0`), and later on a window boundary (`tick % decision_period == 0`) once `start_tick + warm_ticks + decisions × period` is reached. Starting a route:
   - warm-up = `warmup` + `jitter` × u seconds, rounded up to whole decision windows (`warm_ticks`).
   - The entity's `WalkRoutes` (defaults if absent), with `length` replaced by the distance of the whole episode at the command's speed + 1.5 m. `drawStart` on the world's ground field (`groundField(reg)`, which emplaces a level plane when the world has none) gives a point and a direction. When none qualifies, it logs a warning and walks from the last point tried.
   - `GaitCommand::start` = the point (x, z), `heading` = the direction's yaw.
   - The gait starts over: the IK target and chain entities of the old `GaitState`'s feet are destroyed, a fresh `GaitState` is emplaced, `BalanceState` is removed, the `GaitReport` is reset (`is_planted` cleared, `settle_time = -1`).
   - `HumanBot::state.history_valid = false` (no anchor velocity across the jump).
   - `start_tick` = now; `episode++`.
3. Recording marks on `AgentIO`: by default `recordable = false`, `done = truncated = false`. On the last tick of a window (`tick % period == period − 1`) past the warm-up, decision k = (ticks since start − warm) / period: `recordable = true`; at k = 0 the older half of the observation stack (`HumanBot::previous_frame`) is emptied, as in every trainer episode; `done = truncated = true` at the last decision (k + 1 ≥ `decisions`).

## Parameters

| Param | Default | Meaning |
|---|---|---|
| `warmup` | 3.0 | seconds walked before recording starts |
| `jitter` | 1.2 | up to this many more seconds, drawn per route, so recordings start anywhere in the stride |
| `decisions` | 150 | decisions recorded per episode |

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [HumanBotSpawn](../components/HumanBotSpawn.md) | read | tick | `ensureRig`: the rig entity |
| [Rig](../components/Rig.md) | create | tick | `ensureRig`, when missing |
| [RigPose](../components/RigPose.md) | create | tick | `ensureRig`, the spawn pose with the Rig |
| [GaitRoute](../components/GaitRoute.md) | create, readwrite | tick | the route being recorded |
| [GaitCommand](../components/GaitCommand.md) | create, readwrite | tick | speed read; start and heading written |
| [WalkRoutes](../components/WalkRoutes.md) | read | tick | the slope band |
| [GaitState](../components/GaitState.md) | create, read | tick | the old feet's IK entities, then replaced |
| [BalanceState](../components/BalanceState.md) | remove | tick | at each route start |
| [GaitReport](../components/GaitReport.md) | readwrite | tick | reset at each route start |
| [IKTarget](../components/IKTarget.md) | destroy | tick | the feet's target entities |
| [IKChain](../components/IKChain.md) | destroy | tick | the feet's chain entities |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [HumanBot](../components/HumanBot.md) | readwrite | tick | `find`; `state.history_valid`, `previous_frame` |
| [WorldClock](../components/WorldClock.md) | read | tick | tick, dt, decision period |
| [WorldRng](../components/WorldRng.md) | readwrite | tick | jitter, spawn point, direction |
| [AgentIO](../components/AgentIO.md) | write | tick | `recordable`, `done`, `truncated` |
| [GroundField](../components/GroundField.md) | read, create | tick | `groundField(reg)`: a level plane when none |

## Side effects

Destroys the IK entities of the feet at every route start; random draws; a warning log when no route qualifies.

## Order and dependencies

After `AgentFactory` (the `HumanBot` and its body) and the ground system (`GroundPlane` or `GroundTerrain`), before `GaitBase` (which restarts from the fresh `GaitState` at the new start). `Observation@observe` writes the observations it marks. Scenes: `ik_demo_world` template (walker_demo_gait, walker_demo_terrain, walker_demo_terrain_view).

## Tests

[tests/unit/terrain_walker.cpp](../../../tests/unit/terrain_walker.cpp) TW.9 (the gait demo on level ground: the track demo's conventions, 1.36 m/s), TW.10 (on the terrain: routes up, down and across inside the joint limits); TW.1 to TW.3 cover the route drawing functions.
