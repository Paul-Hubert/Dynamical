---
title: "Task"
kind: system
generated: tools/gen_reference.py
class: "HumanBotTaskSys"
scope: "World"
---
# Task
Unity's ArcUpdate: every `arc_frames_60hz` (scaled to the world rate) ticks, a new target is placed and (outside continuous speed mode) a new target speed is drawn.
| | |
|---|---|
| Kind | system |
| Class | `HumanBotTaskSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/agents/humanbot.h:339`](../../../src/logic/agents/humanbot.h#L339), [`src/logic/agents/humanbot.cpp:658`](../../../src/logic/agents/humanbot.cpp#L658), [`src/logic/agents/humanbot.cpp:182`](../../../src/logic/agents/humanbot.cpp#L182), [`src/logic/agents/humanbot.cpp:157`](../../../src/logic/agents/humanbot.cpp#L157) |

## Functionality

Does nothing for an unbuilt or recording bot. Increments `bot.arc_ticks`; when it reaches `arcTicks` (= `arc_frames_60hz * physics_hz / 60`, default 400 at 60 Hz -> 400 ticks) it resets the counter, closes the current eval `WalkLeg` (when `view_truncate`), places a new target and opens a new leg.

`placeTarget` (humanbot.cpp:182): on a terrain (`routes` and `ground` set) a direction is drawn from the spine's ground point with `drawDirection` (walk_routes.cpp:88: up to `direction_tries` golden-angle directions whose path of `length` m stays within the WalkRoutes slope band); none found sets `route_lost` (Termination then truncates the episode); the target is the head + 1000 m along it. Otherwise, with `randomize && random_target`, the target is 20-30 m away at a random angle; else 1000 m toward -z.

`drawSpeed` (humanbot.cpp:157) is called unless the bot is in continuous speed mode: with `randomize && random_speed` and a `speeds` list, one of them is drawn uniformly. (In continuous mode the speed is drawn only at reset.)

## Lifecycle

### `tick`

Counts arc ticks; re-places the target and redraws the speed every arc.

## Expected behaviour

- The target changes every 400 ticks at 60 Hz by default.
- Never moves the target of a recording bot.

## Ordering

After `BodySync` (reads the head and spine positions). Templates `humanbot_world`, `humanbot_terrain_world`, `rig_world`: walker_train, walker_eval, walker_view, devita_train, devita_view (template `humanbot_world`, `resources/scenes/common/humanbot_world.json`); walker_terrain_train, walker_terrain_eval, walker_terrain_view (template `humanbot_terrain_world`); rig_anim, rig_check, walker_demo (template `rig_world`).

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`HumanBot`](../components/HumanBot.md) | **RW** (readwrite) | get | `arc_ticks`, `target`, `target_speed`, `route_lost`, `legs`, `leg_open`; reads params, state, routes, ground |
| [`WorldClock`](../components/WorldClock.md) | **R** (read) | get | `dt` for the arc length |
| [`WorldRng`](../components/WorldRng.md) | **RW** (readwrite) | get | direction / target / speed draws |

## Side effects

- Draws from WorldRng.
- Samples the GroundField (marching cubes blocks may be meshed and cached in TerrainField).

## Scenes

| Scene | Lane |
|---|---|
| `devita_train` | world |
| `devita_view` | world |
| `rig_anim` | world |
| `rig_check` | world |
| `walker_demo` | world |
| `walker_eval` | world |
| `walker_terrain_eval` | world |
| `walker_terrain_train` | world |
| `walker_terrain_view` | world |
| `walker_train` | world |
| `walker_view` | world |

## Tests

- TW.* tests/unit/terrain_walker.cpp

## See also

- [docs/physical-agents/agent-runtime.md](../../../docs/physical-agents/agent-runtime.md)
- [docs/physical-agents/reports/terrain-walker.md](../../../docs/physical-agents/reports/terrain-walker.md)

