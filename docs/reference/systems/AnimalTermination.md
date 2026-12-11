---
title: "AnimalTermination"
kind: system
generated: tools/gen_reference.py
class: "AnimalTerminationSys"
scope: "World"
---
# AnimalTermination
Ends the dynamic animal's episode by a fall (trunk too low, or a body other than a foot / lower leg on the ground) or truncates it by time or lost route.
| | |
|---|---|
| Kind | system |
| Class | `AnimalTerminationSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/animals/animal_agent.h:278`](../../../src/logic/animals/animal_agent.h#L278), [`src/logic/animals/animal_agent.cpp:754`](../../../src/logic/animals/animal_agent.cpp#L754), [`src/logic/animals/animal_agent.cpp:525`](../../../src/logic/animals/animal_agent.cpp#L525), [`src/logic/animals/animal_agent.cpp:67`](../../../src/logic/animals/animal_agent.cpp#L67) |

## Functionality

Skipped when not built or kinematic. Unless `immortal` (the standing test), `AnimalBot::fallen` (src/logic/animals/animal_agent.cpp:525) is evaluated: cause 1 when the trunk's origin is less than `fall_height` (0.55) x the standing height over the ground under it; cause 2 when the lowest point of any segment that may not touch (not a foot or lower leg, and not the neck/head when `neck_may_touch`) is within `touch_margin` (0.004) x the animal height of the ground (`groundUnder`: the world's `GroundField` or y = 0). When fallen and `die_on_fall`, it sets `killed`, records `fall_cause` and `fall_segment`, and parks the world (`Parked::value = true`): the act/every systems stop until the observe phase ends the window and the reset happens.

Otherwise it sets `truncated` when `bot.tick` reaches the episode length (`max_frames_60hz` (2000) converted to the world's physics rate, src/logic/animals/animal_agent.cpp:67; unlimited for `view` without `view_truncate`) or when `route_lost`.

Scenes: `animal_train`, `animal_eval`, `animal_view`, `animal_stand`, `player_deer` (template `animal_world`, resources/scenes/common/animal_world.json), `animal_orders_train`, `animal_orders_eval` (`animal_orders_world`), `animal_terrain_train`, `animal_terrain_eval`, `animal_terrain_view` (`animal_terrain_world`).

## Lifecycle

### `tick`

Fall test, then time / route truncation.

## Expected behaviour

- A limp ragdoll is ended by the fall test; the kinematic walk across its ranges never would be (AA.5, measured by `AnimalChecks`).
- `killed` and `truncated` are cleared only by `resetAnimalBot`.

## Ordering

After `AnimalSync` (the fresh state) and `AnimalTask` (route_lost); before `AnimalRewards@observe` (death reward) and `AnimalEpisode@observe` (done flags).

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`AnimalBot`](../components/AnimalBot.md) | **RW** (readwrite) | get | reads state, params, body, ground; writes `killed`, `fall_cause`, `fall_segment`, `truncated` |
| [`WorldClock`](../components/WorldClock.md) | **R** (read) | get | `dt` for the episode length |
| [`Parked`](../components/Parked.md) | **W** (write) | find | parks the world on a death |

## Side effects

_None._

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

