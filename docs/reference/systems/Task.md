# Task

| | |
|---|---|
| Class | `dy::HumanBotTaskSys` (`src/logic/agents/humanbot.h`, `src/logic/agents/humanbot.cpp`) |
| Registered | `src/logic/agents/humanbot.cpp` — scope World, needs renderer no |
| Params | none (params file / env: `arcFrames`, `randomTarget`, `randomSpeed`, `continuousSpeed`) |
| Runs | world fixed lane, every tick, after `BodySync` (and `Energy`, `EnergyFormulas`), before `Termination` |

## Purpose

The target re-placement of the walker task (Unity's `ArcUpdate`): the commanded direction and speed change every
`arcFrames` frames of 60 Hz.

## Behaviour

Returns when not built or recording. `arc_ticks++`; when it reaches `round(arcFrames x world rate / 60)`:
1. `arc_ticks = 0`, closes the current walk leg (eval only).
2. `placeTarget`: on terrain routes, `drawDirection` from the spine's ground point (target = head + direction x 1000 m);
   when no direction in the band exists, `route_lost = true` (Termination then truncates). Off terrain, random 20 to 30 m
   away when randomising with `randomTarget`, else 1000 m toward -z.
3. Without continuous speed mode, draws a new speed from `speeds` (when randomising and `randomSpeed`).
4. Opens a new walk leg (eval).

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `HumanBot` | context | RW | arc_ticks, target, target_speed, route_lost, legs |
| `WorldClock` | context | R | dt |
| `WorldRng` | context | RW | draws |

## Side effects

Queries the ground field held in `HumanBot::ground` (terrain blocks meshed and cached on first query).

## Interactions

The new target enters the observation at the next Observe phase (`Observation` takes the snapshot); the window's
reward is still rated against the old snapshot.

## Tests and scenes

`tests/unit/terrain_walker.cpp` (TW.5, TW.11: one leg per target), `tests/unit/humanbot.cpp` (S4.3).
