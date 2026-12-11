---
title: "Termination"
kind: system
generated: tools/gen_reference.py
class: "TerminationSys"
scope: "World"
---
# Termination
Decides a fall (kill, which parks the world until the window ends) and the time or route-lost truncation of the episode.
| | |
|---|---|
| Kind | system |
| Class | `TerminationSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/agents/humanbot.h:347`](../../../src/logic/agents/humanbot.h#L347), [`src/logic/agents/humanbot.cpp:673`](../../../src/logic/agents/humanbot.cpp#L673), [`src/logic/agents/humanbot.cpp:215`](../../../src/logic/agents/humanbot.cpp#L215) |

## Functionality

Each tick, for a built bot: `bot.dying = isDying()`, i.e. `currentHeight() < dying_height_factor * est0` (`currentHeight`, humanbot.cpp:234: head above the lower foot; with a ground field, each measured over the ground under it).

A recording bot is only truncated when `tick >= recording_ticks`. Otherwise: when dying and `die_on_fall`, `dying_ticks` grows and once it exceeds `max_dying_frames` the bot is `killed`, the eval leg is closed as fallen and the world's `Parked` flag is set (only the observe-phase systems run until the window ends). When not dying and `reset_on_alive`, `dying_ticks` resets. The episode is truncated when `tick >= episodeTicks` (`max_frames_60hz` scaled to the world rate, default 2000 at 60 Hz; unlimited in view mode without `view_truncate`) or when `route_lost`; a truncation closes the eval leg.

## Lifecycle

### `tick`

Sets dying / killed / truncated, parks the world on a kill.

## Expected behaviour

- A kill parks the world: `Parked::value` true until the next reset.
- Truncation flags stay set until the reset that follows Episode's `done`.

## Ordering

After `BodySync` and `Task`; before the observe phase (`Rewards`, `Observation`, `Episode` read `killed` / `truncated`). Templates `humanbot_world`, `humanbot_terrain_world`, `rig_world`: walker_train, walker_eval, walker_view, devita_train, devita_view (template `humanbot_world`, `resources/scenes/common/humanbot_world.json`); walker_terrain_train, walker_terrain_eval, walker_terrain_view (template `humanbot_terrain_world`); rig_anim, rig_check, walker_demo (template `rig_world`).

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`HumanBot`](../components/HumanBot.md) | **RW** (readwrite) | get | `dying`, `dying_ticks`, `killed`, `truncated`, legs; reads state, est0, params, ground, route_lost |
| [`WorldClock`](../components/WorldClock.md) | **R** (read) | get | `dt` for the episode length |
| [`Parked`](../components/Parked.md) | **W** (write) | find | set true on a kill |

## Side effects

- Parks the world (SystemSet skips non-observe systems).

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

- tests/unit/humanbot.cpp
- TW.* tests/unit/terrain_walker.cpp

## See also

- [docs/physical-agents/agent-runtime.md](../../../docs/physical-agents/agent-runtime.md)
- [docs/physical-agents/simulation.md](../../../docs/physical-agents/simulation.md)

