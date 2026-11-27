# AnimalTask

| | |
|---|---|
| Class | `dy::AnimalTaskSys` (`src/logic/animals/animal_agent.h`, `src/logic/animals/animal_agent.cpp`) |
| Registered | `src/logic/animals/animal_agent.cpp` (`registerAnimalAgents`) — scope World, needs renderer no |
| Params | none (the spawn's `ranges` and `speed`, `orders`) |
| Runs | world fixed lane, Every, after `AnimalSync` (it reads the trunk position on a terrain) |

## Purpose

The command of the physical animal: the same process the recorded walks follow, so the walker cannot tell the two
apart by it. With orders, also the mode and head offsets.

## Behaviour

- **tick(h)**: nothing when the bot is not built or kinematic (the gait player advances the command then).
  1. `advanceCommand(trunk, walk_speed, h)`:
     - With a fixed spawn `speed`, only `command.time` advances.
     - Else `stepCommand`: `time += h`; past `until` a new draw (`drawCommand`: next draw in `segment` seconds; stand,
       walk or run by `ranges.idle` and `ranges.run` (runs only for a body with a run speed); speed in `speed` times
       the walk clip's speed or `run_speed` times the run's; a turn of radius `radius` / `run_radius` lengths, straight
       with probability `straight`, left or right; a stand draws no speed and no turn). Speed and turn are eased toward
       the draw at 2 per second; the heading turns by `turn x speed x h`.
     - On a terrain (routes and ground field), at each new draw (or before the first target) a direction is drawn from
       the routes where the ground stays in the slope band (`drawDirection`); none: `route_lost` (the episode is then
       truncated). The wanted turn is set toward that target heading, clamped to the tightest radius of the ranges.
  2. With orders: when `command.time` reaches `order_until`, a new order (`drawOrder`: Move 45%, Feed 17%, Attack 18%,
     Mate 10%, Rest 10%, with head offsets per mode, clamped to the limits; next order in 2 to 6 s). The wanted speed
     is rescaled to the new mode (`orderSpeed`: Feed 0.15, Mate and Rest 0, others 1); coming from a mode that stood
     still, a new draw is forced. A command redrawn under the current order is scaled by its mode.
- `AnimalBotSteer` (host) can hold the command (`until` = max) and set `wanted_speed` / `wanted_turn`; this system then
  only eases toward them.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `AnimalBot` | context | RW | ctx get: command, route_lost, mode, head, order_until |
| `WorldRng` | context | RW | ctx get: draws |

## Side effects

None.

## Interactions

`AnimalObservation` snapshots the command for the next window; `AnimalRewards` rates the window against the snapshot;
`AnimalTermination` truncates on `route_lost`.

## Tests and scenes

`AA.8` (terrain routes), `AA.10` (stand, walk, run draws) in `tests/unit/animal_agents.cpp`.
