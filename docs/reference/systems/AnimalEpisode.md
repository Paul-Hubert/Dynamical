---
title: "AnimalEpisode"
kind: system
generated: tools/gen_reference.py
class: "AnimalEpisodeSys"
scope: "World"
---
# AnimalEpisode
Observe phase: publishes `done` / `truncated` to the trainer, closes the episode record and schedules the reset.
| | |
|---|---|
| Kind | system |
| Class | `AnimalEpisodeSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/animals/animal_agent.h:299`](../../../src/logic/animals/animal_agent.h#L299), [`src/logic/animals/animal_agent.cpp:890`](../../../src/logic/animals/animal_agent.cpp#L890) |

## Functionality

On the first observe tick after a reset (`fresh`) it clears `io.done` and `io.truncated` and returns. Otherwise, when recording, a walk that has recorded `recording_decisions` decisions is truncated. `io.done = killed || truncated`, `io.truncated = truncated && !killed`. On done it fills the `AnimalEpisode` record (ticks, fell, cause, segment, mean heading error per decision), appends it to `bot.episodes` when `view_truncate` (eval), sets `pending_reset` (the reset is done by `AnimalRewards` on the next observe tick) and parks the world.

Scenes: every animal world (`animal_train`, `animal_eval`, `animal_view`, `animal_stand`, `player_deer` (template `animal_world`, resources/scenes/common/animal_world.json), `animal_orders_train`, `animal_orders_eval` (`animal_orders_world`), `animal_terrain_train`, `animal_terrain_eval`, `animal_terrain_view` (`animal_terrain_world`); `animal_demo`, `animal_demo_view` (template `animal_demo_world`), `animal_demo_terrain` (`animal_demo_terrain_world`)).

## Lifecycle

### `tick`

Done flags, episode record, pending reset, park.

## Expected behaviour

- A recorded walk ends after `recording_decisions` decisions (300 by default, the `episode_decisions` scene variable).
- Finished episodes are kept in `bot.episodes` only with `view_truncate`; the train host drains them.

## Ordering

Last of the observe systems, after `AnimalTermination` (killed/truncated) and `AnimalObservation`.

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`AnimalBot`](../components/AnimalBot.md) | **RW** (readwrite) | get | reads killed/truncated/recorded; writes `fresh`, `truncated`, `episode`, `episodes`, `pending_reset` |
| [`AgentIO`](../components/AgentIO.md) | **W** (write) | get, emplace | `done`, `truncated` |
| [`Parked`](../components/Parked.md) | **W** (write) | find | parks the world at the end of an episode |

## Side effects

_None._

## Scenes

| Scene | Lane |
|---|---|
| `animal_demo` | world@observe |
| `animal_demo_terrain` | world@observe |
| `animal_demo_view` | world@observe |
| `animal_eval` | world@observe |
| `animal_orders_eval` | world@observe |
| `animal_orders_train` | world@observe |
| `animal_stand` | world@observe |
| `animal_terrain_eval` | world@observe |
| `animal_terrain_train` | world@observe |
| `animal_terrain_view` | world@observe |
| `animal_train` | world@observe |
| `animal_view` | world@observe |
| `player_deer` | world@observe |

## Tests

- AA.* tests/unit/animal_agents.cpp

## See also

- [docs/physical-agents/reports/animal-agents.md](../../../docs/physical-agents/reports/animal-agents.md)
- [docs/animals.md](../../../docs/animals.md)

