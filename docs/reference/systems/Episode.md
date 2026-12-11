---
title: "Episode"
kind: system
generated: tools/gen_reference.py
class: "EpisodeSys"
scope: "World"
---
# Episode
Observe phase: publishes `done` / `truncated` to the host and, at an episode end, schedules the reset and parks the world.
| | |
|---|---|
| Kind | system |
| Class | `EpisodeSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/agents/humanbot.h:369`](../../../src/logic/agents/humanbot.h#L369), [`src/logic/agents/humanbot.cpp:894`](../../../src/logic/agents/humanbot.cpp#L894) |

## Functionality

On the first observation after a reset (`bot.fresh`) it clears `fresh`, `done` and `truncated` and returns. Otherwise `io.done = killed || truncated`, `io.truncated = truncated && !killed`; when done, `bot.pending_reset` is set (Rewards resets at the next observe phase) and the world is parked so the physics does not advance an ended episode.

## Lifecycle

### `tick`

Sets AgentIO done/truncated; schedules the reset.

## Expected behaviour

- `done` is never set on the first observation of an episode.
- A truncation by time sends `truncated=true`; a fall sends `truncated=false`.

## Ordering

Last of the observe phase, after `Rewards@observe` and `Observation@observe`. Templates `humanbot_world`, `humanbot_terrain_world`, `rig_world`: walker_train, walker_eval, walker_view, devita_train, devita_view (template `humanbot_world`, `resources/scenes/common/humanbot_world.json`); walker_terrain_train, walker_terrain_eval, walker_terrain_view (template `humanbot_terrain_world`); rig_anim, rig_check, walker_demo (template `rig_world`).

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`HumanBot`](../components/HumanBot.md) | **RW** (readwrite) | get | reads `killed`, `truncated`; writes `fresh`, `pending_reset` |
| [`AgentIO`](../components/AgentIO.md) | **RW** (readwrite) | find, emplace | writes `done`, `truncated` |
| [`Parked`](../components/Parked.md) | **W** (write) | find | set true at an episode end |

## Side effects

- Parks the world.

## Scenes

| Scene | Lane |
|---|---|
| `devita_train` | world@observe |
| `devita_view` | world@observe |
| `rig_anim` | world@observe |
| `rig_check` | world@observe |
| `walker_demo` | world@observe |
| `walker_eval` | world@observe |
| `walker_terrain_eval` | world@observe |
| `walker_terrain_train` | world@observe |
| `walker_terrain_view` | world@observe |
| `walker_train` | world@observe |
| `walker_view` | world@observe |

## Tests

- tests/unit/humanbot.cpp

## See also

- [docs/physical-agents/agent-runtime.md](../../../docs/physical-agents/agent-runtime.md)
- [docs/physical-agents/simulation.md](../../../docs/physical-agents/simulation.md)

