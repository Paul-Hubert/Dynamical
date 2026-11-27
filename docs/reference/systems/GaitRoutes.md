# GaitRoutes

| | |
|---|---|
| Class | `dy::GaitRoutesSys` (`src/logic/agents/walk_routes.h`, `src/logic/agents/walk_routes.cpp`) |
| Registered | `src/logic/agents/walk_routes.cpp` (`registerWalkRoutes`) — scope World, needs renderer no; made with its params |
| Params | `warmup` (float, 3.0): seconds walked before recording; `jitter` (float, 1.2, >= 0): up to this many more seconds, drawn per route; `decisions` (int, 150, >= 1): recorded decisions per route |
| Runs | world fixed lane, every tick, first of the kinematic walk (after `AgentFactory` and the ground system, before `GaitBase`) |

## Purpose

The recording episodes of the kinematic walk (`walker_demo_gait`, `walker_demo_terrain`, template `ik_demo_world`): each
episode walks a fresh route drawn in the slope band, from a stand, and only its stretch after a warm-up is recorded as GAIL
demonstrations (docs/physical-agents/reports/terrain-walker.md).

## Behaviour

Returns without a built `HumanBot` or a rig. `get_or_emplace<GaitRoute>` on the rig entity.

**Route start** (first tick, then on a decision boundary once warm-up + `decisions` windows have passed):
1. Warm-up = `warmup + jitter x u`, rounded up to whole decision windows.
2. The rig's `WalkRoutes` (defaults when absent) with `length` = the distance walked over the whole episode at the command
   speed + 1.5 m; `drawStart` on the ground field: a point within `spawn_radius` of `centre` whose surroundings (two rings
   within `clear`) are gentle, and a direction whose path stays in the band (golden-angle tries). Without one it logs a
   warning and walks from the last point tried.
3. `GaitCommand::start` = the point, `heading` = the direction.
4. The gait restarts standing there: the old leg / arm chain and target entities are destroyed, `GaitState` replaced,
   `BalanceState` removed, `GaitReport::is_planted` and `settle_time` reset, `HumanBot::state.history_valid` cleared.

**Every tick**: `recordable = false`, `done = truncated = false`. On the last tick of a window past the warm-up, decision k:
`recordable = true`; at k = 0 the older half of the observation stack is cleared (as every trainer episode starts);
the last decision sets `done = truncated = true`.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `HumanBot` | context | RW | previous_frame, state.history_valid |
| `HumanBotSpawn` | component | R | ensureRig |
| `Rig`, `RigPose` | component | RW | ensureRig |
| `WorldClock` | context | R | tick, dt, decision_period |
| `AgentIO` | context | W | recordable, done, truncated |
| `GaitRoute` | component | RW | get_or_emplace |
| `GaitCommand` | component | RW | get_or_emplace; start, heading |
| `WalkRoutes` | component | R | get |
| `WorldRng` | context | RW | jitter, spawn and direction draws |
| `GroundField` | context | RW | groundField() |
| `GaitState` | component | RW | try_get, emplace_or_replace |
| `IKChain`, `IKTarget` | component | W | destroy_entity |
| `BalanceState` | component | W | remove |
| `GaitReport` | component | RW | try_get |

## Side effects

Destroys the gait's IK entities at every route start (`GaitFootIK` / `GaitHandIK` recreate them). Warning log when no route
is found.

## Interactions

Before `GaitBase` (which starts from the new command and the fresh `GaitState`). The recorder of the training host reads
`recordable`, `done`, `truncated` with the observation of `Observation@observe`.

## Tests and scenes

`tests/unit/terrain_walker.cpp` (TW.9 the gait demo on level ground, TW.10 on the terrain); scenes `walker_demo_gait`,
`walker_demo_terrain`.
