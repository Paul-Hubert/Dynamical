# AnimalTermination

`AnimalTerminationSys` · [`src/logic/animals/animal_agent.cpp`](../../../src/logic/animals/animal_agent.cpp) · scope World · renderer no · folder [src/logic/animals](../folders/src/logic/animals/README.md)

Ends the physical animal's episode when it falls, and truncates it when its time is up or its route is lost.

## Behaviour

**tick**: returns when the [`AnimalBot`](../components/AnimalBot.md) is not built or is kinematic.
1. Unless the bot is `immortal` (the standing test): `fallen()` returns 1 when the trunk's origin is under `fall_height x stand_height` over the hard ground (soft depth below the surface for a kinematic bot), 2 when a segment that may not touch the ground (not a foot or lower leg, nor the neck when orders allow it) comes within `touch_margin x height` of it. With `die_on_fall`, a fall sets `killed`, `fall_cause`, `fall_segment` and parks the world (`Parked = true`) and returns.
2. `truncated` when `tick >= max_frames_60hz` scaled to the world's step rate (never for a `view` that is not `view_truncate`), or when `route_lost`.

## Parameters
None (`fall_height`, `touch_margin`, `die_on_fall`, `max_frames_60hz` come from the params file and `AgentEnvParams`).

## Components
None.

## Context variables
| Variable | Access | When | What for |
|---|---|---|---|
| [AnimalBot](../components/AnimalBot.md) | readwrite | tick | killed, fall_cause, fall_segment, truncated |
| [WorldClock](../components/WorldClock.md) | read | tick | step length for the episode length |
| [Parked](../components/Parked.md) | write | tick | parks the world on a fall |

## Side effects
None beyond the above.

## Order and dependencies
After [AnimalSync](AnimalSync.md) and [AnimalTask](AnimalTask.md); before the observe phase, where [AnimalRewards](AnimalRewards.md) and [AnimalEpisode](AnimalEpisode.md) read the flags. Templates `animal_world`, `animal_orders_world`, `animal_terrain_world`.

## Tests
`AA.5` (the limp ragdoll is ended, the kinematic walk never is) in `tests/unit/animal_agents.cpp`.
