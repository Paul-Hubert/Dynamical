# AnimalTermination

| | |
|---|---|
| Class | `dy::AnimalTerminationSys` (`src/logic/animals/animal_agent.h`, `src/logic/animals/animal_agent.cpp`) |
| Registered | `src/logic/animals/animal_agent.cpp` (`registerAnimalAgents`) — scope World, needs renderer no |
| Params | none (`AnimalParams`: `die_on_fall` true, `fall_height` 0.55, `touch_margin` 0.004, `max_frames_60hz` 2000) |
| Runs | world fixed lane, Every, after `AnimalSync` and `AnimalTask`, before the observe systems |

## Purpose

Ends the episode of the physical animal by a fall, or truncates it by time or a lost route.

## Behaviour

- **tick**: nothing when the bot is not built or kinematic.
  1. Unless `immortal` (the stand test): `fallen()` is 1 when the trunk's origin is under `fall_height` of its
     standing height over the hard ground, 2 when the lowest point of a segment that is neither a foot nor a lower leg
     (nor, with orders, the neck and head) is within `touch_margin` heights of the ground. With a cause and
     `die_on_fall`: `killed`, cause and segment recorded, the world is parked (`Parked`: only observe systems run until
     the end of the decision window), and the tick ends.
  2. `truncated` when `tick` reaches the episode length (`max_frames_60hz` 60 Hz frames at the world's dt; unlimited
     with `view` and not `view_truncate`) or when the route is lost.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `AnimalBot` | context | RW | ctx get |
| `WorldClock` | context | R | ctx get: dt |
| `Parked` | context | W | ctx find |

## Side effects

None.

## Interactions

`AnimalRewards` gives a killed step `death_penalty` instead of its reward; `AnimalEpisode` turns `killed` and
`truncated` into `AgentIO::done` / `truncated`.

## Tests and scenes

`AA.5` (the limp ragdoll is ended, the kinematic walk never is) in `tests/unit/animal_agents.cpp`.
