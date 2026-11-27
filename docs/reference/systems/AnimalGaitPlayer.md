# AnimalGaitPlayer

| | |
|---|---|
| Class | `dy::AnimalGaitPlayerSys` (`src/logic/animals/animal_agent.h`, `src/logic/animals/animal_agent.cpp`) |
| Registered | `src/logic/animals/animal_agent.cpp` (`registerAnimalAgents`) — scope World, needs renderer no |
| Params | none (the spawn: `gait`, `ranges`, `speed`, `warmup` 2 s, `heading` -1, `soft_depth` -1, `motion: kinematic`) |
| Runs | world fixed lane, Every, after `AnimalFactory` (init order: it needs the built bot) and before `PhysicsStep` (templates `animal_demo_world`, `animal_demo_terrain_world`) |

## Purpose

The demonstrations: the procedural walk of the species (`GaitWalk`, the same work as `AnimalAnimation` +
`AnimalWalkers` + `AnimalGait`) played on the kinematic ragdoll, following its own `WalkCommand`, so that the
recorded observations are those of the procedural walk.

## Behaviour

- **init**: emplaces `AnimalWalkState`. Problems (logged as errors, then nothing is played): no built bot, a body that
  is not kinematic, a species without the asked gait, a clip the gait analysis cannot read, files that fail to load.
  Otherwise the species is loaded straight from `animalsDirectory()` (`AnimalLibrary::loadSpecies`), the walk set up
  (`GaitWalk::setup`), the bind computed (`animalBodyBind`), and for a walk with ranges that run and a body and species
  that run, the run as well. Without a ground field, a `PlaneField` becomes the bot's ground. `demo_restart` is set.
- **tick(h)**:
  1. A new walk (`demo_restart`): run or walk (a run with probability `ranges.run` when there is one); `walks++`; a style
     drawn from the ranges (`drawStyle`, lengths in heights; soft or not per the spawn's `soft_depth`), the soft depth
     kept on the bot; start yaw random, or the spawn's `heading`; on a terrain a start point and direction from the
     routes; `GaitWalk::start` at a random phase; a first command (`only` 2 for a run, 1 for a walk when a run exists);
     warm-up of `warmup` plus up to a cycle, rounded down to whole decision windows (at least one); `recorded = 0`;
     the bodies are teleported this tick.
  2. On the first tick of each decision window, `decisions++` and `window_ticks = 0` (no drive counts them).
  3. `advanceCommand` (as `AnimalTask`, from the walker's position, in the gait clip's speed), `GaitWalk::step` with the
     command's speed and turn, and the command's heading is set to the walker's.
  4. With ranges that stand and not running, the pose is blended joint by joint (in each parent's frame) toward the
     standing pose as the commanded speed falls under half of the slowest walk (smoothstep between 0.06 and 0.5).
  5. `segmentPoses` turns the joints into segment poses; `SetPositionAndRotation` on a new walk (history then invalid,
     so the finite differences restart), else `MoveKinematic` over the tick.
  6. `warm_left--`.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `AnimalBot` | context | RW | ctx find / get |
| `AnimalWalkState` | context | RW | emplace in init; get |
| `WorldRng` | context | RW | ctx get |
| `WorldClock` | context | R | ctx get: tick, decision_period, dt |
| `PhysicsWorld` | context | RW | `physicsWorld(reg)`: teleport or MoveKinematic |

## Side effects

Reads the species files from disk in init; moves Jolt kinematic bodies; logs errors.

## Interactions

`AnimalSync` reads the moved bodies after `PhysicsStep`; `AnimalChecks` checks them; the observe systems record them
(`AnimalObservation` sets `recordable`, `AnimalEpisode` ends a walk after `recording_decisions`, and the reset sets
`demo_restart` for the next).

## Tests and scenes

`AA.5`, `AA.6`, `AA.7`, `AA.8`, `AA.11` (`tests/unit/animal_agents.cpp`).
