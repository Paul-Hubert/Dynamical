---
title: "AnimalGaitPlayer"
kind: system
generated: tools/gen_reference.py
class: "AnimalGaitPlayerSys"
scope: "World"
---
# AnimalGaitPlayer
Demonstrations: plays the procedural walk (`GaitWalk`) of the animal's clip on its kinematic ragdoll, following a `WalkCommand` drawn by the same process as the physical animal's task, for GAIL recordings.
| | |
|---|---|
| Kind | system |
| Class | `AnimalGaitPlayerSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/animals/animal_agent.h:321`](../../../src/logic/animals/animal_agent.h#L321), [`src/logic/animals/animal_agent.h:335`](../../../src/logic/animals/animal_agent.h#L335), [`src/logic/animals/animal_agent.cpp:955`](../../../src/logic/animals/animal_agent.cpp#L955), [`src/logic/animals/animal_agent.cpp:996`](../../../src/logic/animals/animal_agent.cpp#L996), [`src/logic/animals/gait_walk.cpp:93`](../../../src/logic/animals/gait_walk.cpp#L93) |

## Functionality

`init` (src/logic/animals/animal_agent.cpp:955) emplaces `AnimalWalkState`. It needs a built, kinematic `AnimalBot` (otherwise `problem` is set and an error logged). It loads the species directly from the library folder (`AnimalLibrary::loadSpecies(animalsDirectory(), body.species)`, not the context library), picks the clip of the spawn's `gait` (walk, trot or run), and sets up `GaitWalk` (`analyseGait` of the clip, gait_walk.cpp:93). It computes `AnimalBodyBind` (the standing pose of the body file per joint). With `gait: walk`, ranges that run and a body with a run speed it also sets up the run clip (`has_run`). Without a world ground field it creates a `PlaneField` and gives it to the bot. It sets `demo_restart`.

`tick` (src/logic/animals/animal_agent.cpp:996), every 60 Hz tick: on `demo_restart` (first tick and after every reset) it decides whether this walk is a run (probability `ranges.run`), increments `walks`, draws a `GaitStyle` from the ranges (`drawStyle`; soft ground forced by the spawn's `soft_depth`), a yaw (random, the spawn's `heading` when >= 0, or a route start on terrain), starts the walk at a random phase and the command (`beginCommand`, only walks / only runs when the animal has a run), and sets a warm-up of `warmup` seconds plus up to a cycle, rounded to whole decision windows; bodies are teleported on that tick (`history_valid` false). Every tick it counts decision windows itself (no drive does), advances the command (`advanceCommand`, the clip's speed as the walk speed), steps the walk (`GaitWalk::step`: `stepWalker` on the ground field, clip time, stride period from the style, `proceduralWalk` plants the feet) and sets `command.yaw` to the walker's yaw. When the ranges stand (`idle` > 0) and the walk is not a run, as the command speed falls from half to 6 % of the slowest walk the pose is blended joint by joint (in parent space, smoothstep) toward the standing pose of the bind. The joints become segment poses (`segmentPoses`, keeping planted feet when the pose stretches bones) and the kinematic bodies are moved there (`MoveKinematic` over dt, or `SetPositionAndRotation` on a restart). `warm_left` counts down.

Scenes: `animal_demo`, `animal_demo_view` (template `animal_demo_world`), `animal_demo_terrain` (`animal_demo_terrain_world`), run by `tools/train_animal.py` (demo cache) and the `walker_demo_*`/animal demo hosts (src/train/animal_host.cpp).

## Lifecycle

### `init`

Emplaces `AnimalWalkState`, loads the species and sets up the walk (and run); a plane ground when the world has none.

### `tick`

Restart a walk when asked, advance command and walk, blend toward standing, move the kinematic bodies.

## Expected behaviour

- A recorded walk holds the joint limits on every tick, the trunk heading never flips and the reward's speed is the commanded one (AA.6); runs go through the same recorder (AA.7); a walk that stands goes to the standing pose (AA.11).
- `AnimalWalkState::ready` is false (and `problem` explains) when the body is not kinematic, the species lacks the clip or the gait cannot be read; the host reports it (`animalDemoProblem`).

## Ordering

After `AnimalFactory` (its init needs the built bot), before `PhysicsStep` (kinematic targets for that step). `AnimalSync` and `AnimalChecks` follow the step. The reset by `AnimalRewards@observe` sets `demo_restart` for the next tick.

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`AnimalBot`](../components/AnimalBot.md) | **RW** (readwrite) | find, get | command, demo_restart, walks, soft_depth, origin, route_lost, warm_left, recorded, decisions, window_ticks, history_valid; init may set `ground` |
| [`AnimalWalkState`](../components/AnimalWalkState.md) | **RW** (readwrite) | emplace, get | the walk, the run, blended pose, bind, plane, ready/problem |
| [`WorldRng`](../components/WorldRng.md) | **RW** (readwrite) | get | run or walk, style, yaw, phase, warm-up, command draws |
| [`WorldClock`](../components/WorldClock.md) | **R** (read) | get | `decision_period`, `tick` |
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **RW** (readwrite) | get | kinematic bodies moved / teleported |

## Side effects

- Reads the species files (`resources/animals/species/<id>.json` / `.bin`) from disk at init.
- Moves Jolt kinematic bodies.
- Logs errors when the walk cannot be set up.
- Consumes `WorldRng`.

## Scenes

| Scene | Lane |
|---|---|
| `animal_demo` | world |
| `animal_demo_terrain` | world |
| `animal_demo_view` | world |

## Tests

- AA.5, AA.6, AA.7, AA.8, AA.11 tests/unit/animal_agents.cpp

## See also

- [docs/physical-agents/reports/animal-agents.md](../../../docs/physical-agents/reports/animal-agents.md)
- [docs/animals.md](../../../docs/animals.md)

