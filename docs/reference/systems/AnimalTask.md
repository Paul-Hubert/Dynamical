---
title: "AnimalTask"
kind: system
generated: tools/gen_reference.py
class: "AnimalTaskSys"
scope: "World"
---
# AnimalTask
Advances the walk command (`WalkCommand`: speed, turn, heading drawn from `GaitRanges`) of a dynamic animal each tick, steering toward route headings on terrain and redrawing the order (mode, head offsets) when the animal has orders.
| | |
|---|---|
| Kind | system |
| Class | `AnimalTaskSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/animals/animal_agent.h:271`](../../../src/logic/animals/animal_agent.h#L271), [`src/logic/animals/animal_agent.cpp:733`](../../../src/logic/animals/animal_agent.cpp#L733), [`src/logic/animals/animal_agent.cpp:98`](../../../src/logic/animals/animal_agent.cpp#L98), [`src/logic/animals/animal_agent.cpp:127`](../../../src/logic/animals/animal_agent.cpp#L127), [`src/logic/animals/gait_walk.cpp:69`](../../../src/logic/animals/gait_walk.cpp#L69) |

## Functionality

Skipped when the bot is not built or is kinematic (the gait player advances the command of the demonstrations itself, with the same functions, so the two command processes cannot be told apart).

`advanceCommand` (src/logic/animals/animal_agent.cpp:98): with a fixed spawn `speed` it only advances `command.time`. Otherwise `stepCommand` (gait_walk.cpp:69) adds dt to the time, redraws when `time >= until` (`drawCommand`, gait_walk.cpp:23: next draw after `ranges.segment` seconds; stand with probability `idle`, run with `run` when the body has a run speed, else walk; speed `ranges.speed` x the walk clip speed or `run_speed` x the run speed; a turn of radius `ranges.radius` (or `run_radius`) lengths, straight with probability `straight`; a stand has no speed and no turn), eases speed and turn toward the wanted ones (rate 2/s) and integrates the heading (`yaw += turn x speed x dt`). On terrain worlds (routes and a ground field), whenever a new draw happened or there is no target yet, `drawDirection` picks a heading where the ground stays inside the route's slope band (no direction: `route_lost`, which truncates the episode); the wanted turn then steers toward that target heading, clamped to the tightest trained turn (`1 / (radius[0] x length)`).

With `orders` (src/logic/animals/animal_agent.cpp:738): when `command.time` passes `order_until`, `drawOrder` (src/logic/animals/animal_agent.cpp:127) draws a new mode (Move 45 %, Feed 17 %, Attack 18 %, Mate 10 %, Rest 10 %) with head offsets suited to it (Feed: head down 0.5 to 1.1 rad; Attack: forward and around; Move: half the time a look aside; others small), clamped to the head limits, and the next order time 2 to 6 s later. The command's wanted speed is rescaled by `orderSpeed` (Feed 0.15, Mate and Rest 0, otherwise 1): from a still mode the command is redrawn at once. A command redrawn under the current order has its wanted speed scaled by the order's factor.

Scenes: `animal_train`, `animal_eval`, `animal_view`, `animal_stand`, `player_deer` (template `animal_world`, resources/scenes/common/animal_world.json), `animal_orders_train`, `animal_orders_eval` (`animal_orders_world`), `animal_terrain_train`, `animal_terrain_eval`, `animal_terrain_view` (`animal_terrain_world`).

## Lifecycle

### `tick`

`advanceCommand`, then the order process when `orders`.

## Expected behaviour

- Ranges that only walk (idle = run = 0) draw what they always drew; with idle and run the three kinds come in their parts and speed alone tells them apart (AA.10).
- The heading changes at `turn x speed`; speed and turn reach a new draw in about a second.
- On terrain, `route_lost` is set when no direction in the slope band is found (the episode is truncated by `AnimalTermination`).

## Ordering

After `AnimalSync` (reads the trunk position for route draws); before `AnimalRewards@observe` / `AnimalObservation@observe`, which snapshot the command for the next window. `AnimalBotSteer` (host) may override the command between steps (`until = never`).

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`AnimalBot`](../components/AnimalBot.md) | **RW** (readwrite) | get | `command` (time, until, speed, turn, yaw, wanted_*, target), `route_lost`, `mode`, `head`, `order_until`; reads routes, ground, ranges, body |
| [`WorldRng`](../components/WorldRng.md) | **RW** (readwrite) | get | draws of commands, directions and orders |

## Side effects

- Consumes the world's `WorldRng` stream.

## Scenes

| Scene | Lane |
|---|---|
| `animal_eval` | world |
| `animal_orders_eval` | world |
| `animal_orders_train` | world |
| `animal_stand` | world |
| `animal_terrain_eval` | world |
| `animal_terrain_train` | world |
| `animal_terrain_view` | world |
| `animal_train` | world |
| `animal_view` | world |
| `player_deer` | world |

## Tests

- AA.* tests/unit/animal_agents.cpp

## See also

- [docs/physical-agents/reports/animal-agents.md](../../../docs/physical-agents/reports/animal-agents.md)
- [docs/animals.md](../../../docs/animals.md)
- [docs/action-agents.md](../../../docs/action-agents.md)

