---
title: "GaitRoutes"
kind: system
generated: tools/gen_reference.py
class: "GaitRoutesSys"
scope: "World"
---
# GaitRoutes
The recording episodes of the kinematic walk (GAIL demonstrations): each episode walks a fresh route drawn in the WalkRoutes slope band, unrecorded during a warm-up, then `decisions` decisions are marked recordable and the last one done.
| | |
|---|---|
| Kind | system |
| Class | `GaitRoutesSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/agents/walk_routes.h:78`](../../../src/logic/agents/walk_routes.h#L78), [`src/logic/agents/walk_routes.cpp:140`](../../../src/logic/agents/walk_routes.cpp#L140), [`src/logic/agents/walk_routes.cpp:146`](../../../src/logic/agents/walk_routes.cpp#L146), [`src/logic/agents/walk_routes.cpp:187`](../../../src/logic/agents/walk_routes.cpp#L187), [`src/logic/agents/walk_routes.cpp:100`](../../../src/logic/agents/walk_routes.cpp#L100) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `warmup` | float | 3.0 | seconds walked on each route before it is recorded |
| `jitter` | float | 1.2 | up to this many more seconds of warm-up, drawn per route (clamped >= 0), so recordings start anywhere in the stride |
| `decisions` | int | 150 | decisions recorded per route (clamped >= 1) |

## Functionality

Each tick (for a built HumanBot with a rig entity, `ensureRig`), get-or-emplaces `GaitRoute` on the rig entity. A route starts at the first tick and whenever, on a decision boundary, `warm_ticks + decisions x decision_period` ticks have passed since the route's start.

`start` (walk_routes.cpp:146): warm-up = `warmup + jitter x uniform`, rounded up to whole decision windows; the entity's `WalkRoutes` (or defaults) with `length` set to the distance walked at the command speed over the whole episode + 1.5 m; `drawStart` on the ground field (spawn point within `spawn_radius` of `centre` whose surroundings within `clear` are gentle, and a direction whose path stays in the up/down/across band; logs a warning and walks from the last point tried when none qualifies). The `GaitCommand` (get-or-emplace) gets `start` = the point and `heading` = the direction. The gait starts over: the leg chain and target entities in the old `GaitState` are destroyed, `GaitState` is replaced by a fresh one, `BalanceState` removed, the `GaitReport`'s planted marks and settle time cleared, and the HumanBot's anchor history invalidated. `start_tick` and `episode` are updated.

Then the AgentIO is set for the recorder: `recordable = false`, `done = truncated = false`, except on the last tick of each decision window after the warm-up, which is recordable; on the first recorded window the observation stack's older half is zeroed (`previous_frame`); the window with index `decisions - 1` sets `done = truncated = true`.

## Lifecycle

### `tick`

Starts routes; marks AgentIO recordable / done for the demonstration recorder.

## Expected behaviour

- Exactly `decisions` recordable observations per route.
- Recording never starts before the warm-up; each route restarts the gait from a stand.
- GAIL demos of the kinematic walk (1.36 m/s) on gentle ground.

## Ordering

First of the gait lane, before `GaitBase` (it replaces GaitState and the command). After `AgentFactory` and the ground system. Template `ik_demo_world`: walker_demo_gait, walker_demo_terrain, walker_demo_terrain_view (template `ik_demo_world`).

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`HumanBotSpawn`](../components/HumanBotSpawn.md) | **R** (read) | view | ensureRig: the rig entity |
| [`Rig`](../components/Rig.md) | **W** (write) | all_of, emplace | ensureRig |
| [`RigPose`](../components/RigPose.md) | **W** (write) | emplace_or_replace | ensureRig (spawn pose on first use) |
| [`GaitRoute`](../components/GaitRoute.md) | **RW** (readwrite) | get_or_emplace | episode, found, from, direction, start_tick, warm_ticks |
| [`WalkRoutes`](../components/WalkRoutes.md) | **R** (read) | all_of, get | slope band and spawn area |
| [`GaitCommand`](../components/GaitCommand.md) | **RW** (readwrite) | get_or_emplace | reads speed; writes start and heading |
| [`GaitState`](../components/GaitState.md) | **RW** (readwrite) | try_get, emplace_or_replace | old chains/targets destroyed, then reset |
| [`BalanceState`](../components/BalanceState.md) | **W** (write) | remove | dropped at each route start |
| [`GaitReport`](../components/GaitReport.md) | **RW** (readwrite) | try_get | planted marks and settle time cleared |
| [`IKChain`](../components/IKChain.md) | **W** (write) | destroy_entity | the old leg chain entities |
| [`IKTarget`](../components/IKTarget.md) | **W** (write) | destroy_entity | the old leg target entities |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`HumanBot`](../components/HumanBot.md) | **RW** (readwrite) | find, get | `previous_frame` zeroed, `state.history_valid` cleared |
| [`WorldClock`](../components/WorldClock.md) | **R** (read) | get | `tick`, `dt`, `decision_period` |
| [`WorldRng`](../components/WorldRng.md) | **RW** (readwrite) | get | warm-up jitter, spawn and direction draws |
| [`AgentIO`](../components/AgentIO.md) | **RW** (readwrite) | find, emplace | `recordable`, `done`, `truncated` |
| [`GroundField`](../components/GroundField.md) | **RW** (readwrite) | find, emplace | `groundField(reg)` for drawStart |

## Side effects

- Destroys and (through GaitFootIK next tick) recreates the leg IK entities at each route.
- Draws from WorldRng.
- Logs a warning when no route is found.

## Scenes

| Scene | Lane |
|---|---|
| `walker_demo_gait` | world |
| `walker_demo_terrain` | world |
| `walker_demo_terrain_view` | world |

## Tests

- TW.* tests/unit/terrain_walker.cpp

## See also

- [docs/physical-agents/reports/terrain-walker.md](../../../docs/physical-agents/reports/terrain-walker.md)
- [docs/physical-agents/ik-gait.md](../../../docs/physical-agents/ik-gait.md)

