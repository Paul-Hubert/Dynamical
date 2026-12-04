# AnimalTask

`AnimalTaskSys` · [`src/logic/animals/animal_agent.cpp`](../../../src/logic/animals/animal_agent.cpp) · scope World · renderer no · folder [src/logic/animals](../folders/src/logic/animals/README.md)

The task of the physical animal: the walk command it is asked to follow, by the same process the recorded walks follow (`logic/animals/gait_walk.h`), so a policy cannot tell the two apart by it. With orders (docs/action-agents.md) it also draws the mode and the head offsets.

## Behaviour

**tick(h)**: returns when the [`AnimalBot`](../components/AnimalBot.md) is not built or is kinematic.

1. `advanceCommand()`:
   - With a spawn `speed` > 0 the command is fixed (straight ahead); only its time advances.
   - Else `stepCommand()`: time += h; when `until` is reached a new draw from the `GaitRanges` (stand / walk / run by `idle` and `run`, speed in `speed` or `run_speed` times the clip's, turn radius in `radius` or `run_radius` lengths, straight with probability `straight`, next draw in `segment` seconds); speed and turn eased toward the draw at 2/s; heading turned by `turn x speed x h`.
   - On a terrain (routes and ground field): at each new draw (or without a target) a direction is drawn where the ground stays within the slope band (`drawDirection`); none found sets `route_lost` (which truncates the episode). The wanted turn then steers toward that heading, no tighter than the ranges' tightest radius.
2. With orders:
   - When `command.time >= order_until`: a new order (`drawOrder`: Move 45%, Feed 17%, Attack 18%, Mate 10%, Rest 10%; head yaw and pitch offsets drawn per mode and clamped; next order in 2..6 s). The command in force is rescaled to the new mode's speed factor (Feed 0.15, Mate and Rest 0, others 1); coming from a mode that stood still it is drawn again (`until = time`).
   - Else, when the command was just redrawn, its wanted speed is scaled by the current mode's factor.

## Parameters
None (the ranges file of the `AnimalSpawn` and its `speed`).

## Components
None.

## Context variables
| Variable | Access | When | What for |
|---|---|---|---|
| [AnimalBot](../components/AnimalBot.md) | readwrite | tick | command, route_lost, mode, head, order_until |
| [WorldRng](../components/WorldRng.md) | readwrite | tick | command, direction and order draws |

## Side effects
- Consumes the world's random stream.

## Order and dependencies
After [AnimalSync](AnimalSync.md) (the trunk position for routes), before [AnimalTermination](AnimalTermination.md) and the observe phase ([AnimalObservation](AnimalObservation.md) snapshots the command). In `player_deer`, [AnimalBotSteer](AnimalBotSteer.md) sets `until` to never so no draw happens while the animal is steered. Templates `animal_world`, `animal_orders_world`, `animal_terrain_world`.

## Tests
`AA.10` (commands that stand, walk and run) and `AA.8` (terrain routes) in `tests/unit/animal_agents.cpp`.
