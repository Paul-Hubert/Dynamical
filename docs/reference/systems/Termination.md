# Termination

| | |
|---|---|
| Class | `dy::TerminationSys` (`src/logic/agents/humanbot.h`, `src/logic/agents/humanbot.cpp`) |
| Registered | `src/logic/agents/humanbot.cpp` — scope World, needs renderer no |
| Params | none (params / env: `dyingHeightFactor`, `dieOnFall`, `maxDyingFrames`, `resetOnAlive`, `max_frames_60hz`) |
| Runs | world fixed lane, every tick, after `Task`, before `DeVitaStepStat` and the Observe phase (`Rewards`, `Observation`, `Episode`) |

## Purpose

Decides when a walker episode is killed (a fall) or truncated (time limit, lost route, recording length).

## Behaviour

Returns when not built. `dying = currentHeight() < dyingHeightFactor x est0`; `currentHeight` is the head over the lower
foot, each measured over the ground under it when a ground field exists (so a slope does not make the walker taller).

- Recording: truncated once `tick >= recording_ticks`; nothing else.
- Dying with `dieOnFall`: `dying_ticks++`; past `maxDyingFrames` the episode is killed: `killed = true`, the walk leg closes
  as a fall and the world is **parked** (`Parked::value = true`): the rest of the decision window's ticks are skipped.
- Not dying with `resetOnAlive`: `dying_ticks = 0`.
- Truncated when `tick >= max_frames_60hz` scaled to the world rate (never in view mode without `view_truncate`) or when
  `route_lost`; the leg closes.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `HumanBot` | context | RW | dying, dying_ticks, killed, truncated, legs |
| `WorldClock` | context | R | dt |
| `Parked` | context | W | find; set on a kill |

## Side effects

Parks the world on a kill.

## Interactions

`Rewards` reads `killed` / `truncated` for the death penalty or win reward; `Episode` turns them into `done` / `truncated`.

## Tests and scenes

`tests/unit/humanbot.cpp` (S4.3: kills and resets), `tests/unit/terrain_walker.cpp` (TW.4, TW.6, TW.7: height over the ground).
