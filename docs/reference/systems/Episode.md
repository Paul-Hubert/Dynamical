# Episode

| | |
|---|---|
| Class | `dy::EpisodeSys` (`src/logic/agents/humanbot.h`, `src/logic/agents/humanbot.cpp`) |
| Registered | `src/logic/agents/humanbot.cpp` — scope World, needs renderer no |
| Params | none |
| Runs | world fixed lane, `Episode@observe`, last of the Observe phase (after `Rewards`, `Observation`) |

## Purpose

Tells the host whether this observation ends the episode.

## Behaviour

Returns when not built. The first Observe phase after a reset (`fresh`) only clears `fresh`, `done` and `truncated`.
Otherwise `done = killed || truncated`, `truncated = truncated && !killed`. When done, `pending_reset = true` (the next
`Rewards` resets) and the world is parked until the next window.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `HumanBot` | context | RW | fresh, killed, truncated read; pending_reset written |
| `AgentIO` | context | W | done, truncated |
| `Parked` | context | W | find; set when done |

## Side effects

Parks the world when the episode ended.

## Interactions

`Rewards` performs the reset one window later; the host sends the terminal observation first.

## Tests and scenes

`tests/unit/humanbot.cpp` (S4.3: ids stable over kills and resets), `tests/protocol/*` through the walker scenes.
