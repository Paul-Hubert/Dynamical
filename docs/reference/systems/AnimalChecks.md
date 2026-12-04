# AnimalChecks

`AnimalChecksSys` · [`src/logic/animals/animal_agent.cpp`](../../../src/logic/animals/animal_agent.cpp) · scope World · renderer no · folder [src/logic/animals](../folders/src/logic/animals/README.md)

Checks a recording of demonstrations as it is made, so a bad body file or a broken procedural walk shows before training: joints out of their limits, bodies under the ground, falls, stretched anchors, sliding feet, jumps in the observation, the speed against the command.

## Behaviour

**preinit**: emplaces [`AnimalDemoChecks`](../components/AnimalDemoChecks.md).

**tick**: returns when the [`AnimalBot`](../components/AnimalBot.md) is not built, still warming up, or about to restart a walk. Per tick:
1. `ticks++`; per joint the excess outside its limits (`limitExcess(jointAngles(...))`), the worst kept with its joint; ticks with more than 0.5 degree counted.
2. Lowest point of every segment over the hard ground, the lowest kept with its segment.
3. The fall test (`fallen()`): ticks it would have ended the episode, with cause and segment.
4. With a ready [`AnimalWalkState`](../components/AnimalWalkState.md): stretch (furthest a segment's origin is from where its parent holds it) and the horizontal speed of planted feet (planted for 0.05 s or more); every 256 ticks, with 64 samples or more, `foot_slide` = their 99th percentile.

On the last tick of a decision window (before the observe phase changes the snapshot):
5. While recording, progress along the commanded direction and the commanded distance are summed (whole recording and current walk); between walks, the walk's `|progress / commanded - 1|` updates `speed_error`.
6. The observation frame is compared with the last decision's: the largest change of an axis and of a velocity (with segments), decisions where an axis changed by more than 0.6, decisions where the trunk's heading turned by more than 60 degrees.
7. `decisions++`; decisions per command kind; distance covered while the command stood.

## Parameters
None.

## Components
None.

## Context variables
| Variable | Access | When | What for |
|---|---|---|---|
| [AnimalDemoChecks](../components/AnimalDemoChecks.md) | create, readwrite | preinit, tick | the measures |
| [AnimalBot](../components/AnimalBot.md) | read | tick | state, command, snapshot |
| [AnimalWalkState](../components/AnimalWalkState.md) | read | tick | planted feet of the walk |
| [WorldClock](../components/WorldClock.md) | read | tick | window boundaries, dt |

## Side effects
None. `src/train/animal_host.cpp` writes `AnimalDemoChecks::json()` out with the demonstrations.

## Order and dependencies
After [AnimalSync](AnimalSync.md) and before the `@observe` systems. Templates `animal_demo_world`, `animal_demo_terrain_world`.

## Tests
`AA.6` (limits hold, the heading never flips, the measured speed is the commanded one), `AA.7`, `AA.8`, `AA.11` in `tests/unit/animal_agents.cpp`.
