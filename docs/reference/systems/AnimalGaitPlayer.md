# AnimalGaitPlayer

`AnimalGaitPlayerSys` · [`src/logic/animals/animal_agent.cpp`](../../../src/logic/animals/animal_agent.cpp) · scope World · renderer no · folder [src/logic/animals](../folders/src/logic/animals/README.md)

Makes the demonstrations for imitation learning: plays the procedural walk of the animal's species on its kinematic ragdoll, following a command drawn by the same process as the physical animal's task, with a gait style drawn per walk from the ranges. The recorded observations are then those of a body that walks as the clips do.

## Behaviour

**init**: emplaces [`AnimalWalkState`](../components/AnimalWalkState.md).
- No built [`AnimalBot`](../components/AnimalBot.md): `problem = "no animal"`, nothing else.
- Not kinematic: error logged, nothing else.
- Loads the species straight from the library folder (`AnimalLibrary::loadSpecies(animalsDirectory(), body.species)`), picks the `gait` clip (walk, trot, run) and sets up a `GaitWalk` on it; with a `walk` gait and ranges that run, for a body with a run speed and a species with a run clip, also a run `GaitWalk`. Computes the body bind (`animalBodyBind`). Any failure is logged as an error and leaves the state not ready.
- Without a ground field, gives the bot a level `PlaneField`. Sets `demo_restart`.

**tick(h)**: nothing when not ready.
1. New walk (`demo_restart`): run or walk drawn by `ranges.run` (when there is a run); a `GaitStyle` drawn from the ranges (soft depth forced by the spawn's `soft_depth`), its soft depth kept on the bot; start yaw random, or the spawn's `heading`, or from a route start on a terrain; `GaitWalk::start` at a random phase; a new command (`only` = run or walk-and-stand when there is a run); warm-up = `warmup + random x cycle period`, rounded to whole decision windows (at least one); `recorded = 0`; the bodies are teleported this tick.
2. Counts a decision on window boundaries (`WorldClock::tick % decision_period == 0`), since no drive does it.
3. Advances the command (as [AnimalTask](AnimalTask.md) does), steps the walk at its speed and turn over the ground, and sets the command's heading to the walker's.
4. With ranges that stand (`idle`) and not running: blends the pose joint by joint toward the body's standing pose as the command slows under half the slowest walk (smoothstep).
5. `segmentPoses()` turns the joints into segment poses; the Jolt bodies are teleported (`SetPositionAndRotation`, history invalidated) on a new walk, else moved with `MoveKinematic`. `warm_left` counts down.

## Parameters
None (from the `AnimalSpawn`: `gait`, `ranges`, `warmup`, `heading`, `soft_depth`, `speed`).

## Components
None.

## Context variables
| Variable | Access | When | What for |
|---|---|---|---|
| [AnimalWalkState](../components/AnimalWalkState.md) | create, readwrite | init, tick | the walks, bind, blended pose |
| [AnimalBot](../components/AnimalBot.md) | readwrite | init, tick | ground, command, recording counters, soft depth, origin |
| [WorldRng](../components/WorldRng.md) | readwrite | tick | gait, style, heading, phase, warm-up, command |
| [WorldClock](../components/WorldClock.md) | read | tick | tick, decision period |
| [PhysicsWorld](../components/PhysicsWorld.md) | readwrite | tick | kinematic bodies moved |

## Side effects
- Reads the species files from disk at init (not through the `AnimalLibrary` context variable).
- Moves Jolt kinematic bodies.
- Logs an error when it cannot play.

## Order and dependencies
After [AnimalFactory](AnimalFactory.md) (needs the built kinematic bot; the spawn has `motion: kinematic`), before `PhysicsStep`, then [AnimalSync](AnimalSync.md), [AnimalChecks](AnimalChecks.md) and the observe systems. Templates `animal_demo_world`, `animal_demo_terrain_world` (scenes `animal_demo`, `animal_demo_view`, `animal_demo_terrain`).

## Tests
`AA.5`, `AA.6`, `AA.7` (run), `AA.8` (terrain), `AA.11` in `tests/unit/animal_agents.cpp`.
