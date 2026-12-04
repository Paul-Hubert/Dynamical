# src/logic/animals

The animals of the library and everything that moves them: loading the skinned animals and their clips, playing them, the procedural walk read out of a walk clip, herds over the terrain, animals steered by a rider, and the physical animals (a ragdoll per animal on Jolt, driven by a policy) with their task, rewards, observations and the demonstrations of the procedural walk for imitation learning.

Two kinds of animals live here:
- **Kinematic** (host registry): an entity with `Transform` + [`Animal`](../../../../components/Animal.md); [AnimalAnimation](../../../../systems/AnimalAnimation.md) writes its [`AnimalPose`](../../../../components/AnimalPose.md), [AnimalGait](../../../../systems/AnimalGait.md) plants its feet, `AnimalPass` (renderer) draws it. Moved by [Herds](../../../../systems/Herds.md), [AnimalWalkers](../../../../systems/AnimalWalkers.md), [SteeredWalk](../../../../systems/SteeredWalk.md) or placed by [AnimalLineup](../../../../systems/AnimalLineup.md).
- **Physical** (a world's registry): the [`AnimalBot`](../../../../components/AnimalBot.md) context variable made by [AnimalFactory](../../../../systems/AnimalFactory.md) from an [`AnimalSpawn`](../../../../components/AnimalSpawn.md), on the shared ragdoll build of `src/logic/agents`. The host sees it through [AnimalBotSteer](../../../../systems/AnimalBotSteer.md)'s proxy.

## Files

| File | What it holds |
|---|---|
| [animal.h](../../../../../../src/logic/animals/animal.h) / [.cpp](../../../../../../src/logic/animals/animal.cpp) | `AnimalSpecies` (skeleton, materials, LODs, clips, sampling), `AnimalLibrary` (the index, species loaded on first use), `Animal`, `AnimalPose`, `AnimalStats`, `evaluate()`, `AnimalAnimationSys` |
| [gait.h](../../../../../../src/logic/animals/gait.h) / [.cpp](../../../../../../src/logic/animals/gait.cpp) | `analyseGait` (legs and stance read from a clip), `GaitStyle` (17 parameters), `AnimalGait`, `GaitModels`, `GaitStyleOverride`, `proceduralWalk`, `AnimalGaitSys` |
| [gait_scene.h](../../../../../../src/logic/animals/gait_scene.h) / [.cpp](../../../../../../src/logic/animals/gait_scene.cpp) | `AnimalWalker`, `walkerCurvature`, `stepWalker` (a path over the ground), `AnimalWalkersSys` |
| [gait_walk.h](../../../../../../src/logic/animals/gait_walk.h) / [.cpp](../../../../../../src/logic/animals/gait_walk.cpp) | `WalkCommand` and its draws (`drawCommand`, `startCommand`, `stepCommand`, `commandKind`), `drawStyle`, `GaitWalk` (one animal walking procedurally without a registry) |
| [gait_dataset.h](../../../../../../src/logic/animals/gait_dataset.h) / [.cpp](../../../../../../src/logic/animals/gait_dataset.cpp) | `GaitRanges` (what commands and styles are drawn from; `resources/agents/ranges/*.json`), `writeGaitDemos` (the `gait_dataset` tool) |
| [animal_lineup.h](../../../../../../src/logic/animals/animal_lineup.h) / [.cpp](../../../../../../src/logic/animals/animal_lineup.cpp) | `levelGround`, `AnimalShow`, `AnimalLineupSys`, and `registerAnimals()` (registers AnimalAnimation, AnimalGait, AnimalWalkers, AnimalLineup, HerdWatch, Herds) |
| [herd.h](../../../../../../src/logic/animals/herd.h) / [.cpp](../../../../../../src/logic/animals/herd.cpp) | `HerdDefinition` (`resources/herds/*.herds.json`), `HerdAnimal`, `HerdStats`, `HerdSys`, `HerdWatchSys` |
| [steer.h](../../../../../../src/logic/animals/steer.h) / [.cpp](../../../../../../src/logic/animals/steer.cpp) | `AnimalSteer`, `SteeredWalk`, `AnimalBotProxy`, `AnimalSkin`, `headingOf`, `SteeredWalkSys`, `AnimalBotSteerSys`, `registerAnimalSteer()` |
| [animal_body.h](../../../../../../src/logic/animals/animal_body.h) / [.cpp](../../../../../../src/logic/animals/animal_body.cpp) | `generateAnimalBody` (body files from the skin, the clips and the gait: the `animal_body` tool), `AnimalBody` and its loading, joint angles and limits, `animalBodyBind`, `segmentPoses`, `skeletonFromSegments` |
| [animal_agent.h](../../../../../../src/logic/animals/animal_agent.h) / [.cpp](../../../../../../src/logic/animals/animal_agent.cpp) | `AnimalParams`, `AnimalSpawn` (scene component), `AnimalBot`, `AnimalMode` and orders, `rateAnimal`, `observeAnimal`, the free functions for any bot (`buildAnimalRagdoll`, `standAnimalBot`, `driveAnimalBot`, `syncAnimalBot`, `resetAnimalBot`), the eleven world systems, `AnimalWalkState`, `AnimalDemoChecks`, `animalStandTest`, `registerAnimalAgents()` |

## Systems

| System | Scope | What it does |
|---|---|---|
| [AnimalAnimation](../../../../systems/AnimalAnimation.md) | Host | clips and cross fades to `AnimalPose` |
| [AnimalGait](../../../../systems/AnimalGait.md) | Host | procedural walk over the clip pose |
| [AnimalWalkers](../../../../systems/AnimalWalkers.md) | Host | animals on test paths (`animals_gait`) |
| [AnimalLineup](../../../../systems/AnimalLineup.md) | Host | the library in rows (`animals_test`) |
| [Herds](../../../../systems/Herds.md) | Host | herds anchored to the world, grazing and moving on |
| [HerdWatch](../../../../systems/HerdWatch.md) | Host | camera round a herd |
| [SteeredWalk](../../../../systems/SteeredWalk.md) | Host | kinematic animals follow an `AnimalSteer` |
| [AnimalBotSteer](../../../../systems/AnimalBotSteer.md) | Host | host proxy of each world's physical animal, steer to command |
| [AnimalFactory](../../../../systems/AnimalFactory.md) | World | builds the `AnimalBot` and its ragdoll |
| [AnimalDrive](../../../../systems/AnimalDrive.md) | World | action to joint drives (`@act`) |
| [AnimalSoftGround](../../../../systems/AnimalSoftGround.md) | World | drag of the soft layer |
| [AnimalGaitPlayer](../../../../systems/AnimalGaitPlayer.md) | World | procedural walk on the kinematic body (demonstrations) |
| [AnimalSync](../../../../systems/AnimalSync.md) | World | segment states after the physics step |
| [AnimalChecks](../../../../systems/AnimalChecks.md) | World | checks of a recording |
| [AnimalTask](../../../../systems/AnimalTask.md) | World | walk command and orders |
| [AnimalTermination](../../../../systems/AnimalTermination.md) | World | fall and time limit |
| [AnimalRewards](../../../../systems/AnimalRewards.md) | World | reward, stats, reset (`@observe`) |
| [AnimalObservation](../../../../systems/AnimalObservation.md) | World | observation (`@observe`) |
| [AnimalEpisode](../../../../systems/AnimalEpisode.md) | World | done / truncated (`@observe`) |

All System subclasses of the folder are registered; there is no unregistered one.

## Components and context variables

Components: [Animal](../../../../components/Animal.md), [AnimalPose](../../../../components/AnimalPose.md), [AnimalGait](../../../../components/AnimalGait.md), [AnimalWalker](../../../../components/AnimalWalker.md), [AnimalShow](../../../../components/AnimalShow.md), [HerdAnimal](../../../../components/HerdAnimal.md), [AnimalSteer](../../../../components/AnimalSteer.md), [SteeredWalk](../../../../components/SteeredWalk.md), [AnimalBotProxy](../../../../components/AnimalBotProxy.md), [AnimalSkin](../../../../components/AnimalSkin.md) (tag), [AnimalSpawn](../../../../components/AnimalSpawn.md) (the only one scenes can declare).

Context variables: [AnimalLibrary](../../../../components/AnimalLibrary.md), [AnimalStats](../../../../components/AnimalStats.md), [GaitModels](../../../../components/GaitModels.md), [GaitStyleOverride](../../../../components/GaitStyleOverride.md), [HerdStats](../../../../components/HerdStats.md), [HerdSys](../../../../components/HerdSys.md) (a `HerdSys*`), [AnimalBot](../../../../components/AnimalBot.md) (a component in the sandbox), [AnimalWalkState](../../../../components/AnimalWalkState.md), [AnimalDemoChecks](../../../../components/AnimalDemoChecks.md).

## Around it

- `src/renderer/passes/animal_pass.*` draws `Animal` + `AnimalPose` and writes `AnimalStats`; `src/view/animal_view.cpp` (AnimalAgentView) draws a world's ragdoll with the species' skin (`AnimalSkin`).
- `src/logic/agents`: the ragdoll build, `AgentIO`, `GroundField` / `TerrainField` / `PlaneField`, `WalkRoutes`, the human walker these systems mirror.
- `src/logic/player/mount.*`: `Mountables`, `Mounting`, `MountSteering`, `RiderSeat` write `AnimalSteer` and read `AnimalPose`, `AnimalBotProxy`.
- `src/logic/sandbox`: many `AnimalBot`s as components, through the free functions of `animal_agent.h`.
- `src/view/camera_walk.cpp` asks `HerdSys` and `HerdStats` for herds along its walk; `src/view/systems/debug_menu.cpp` shows `HerdStats`, `AnimalStats` and edits `GaitStyleOverride`.
- `src/train/animal_host.cpp`: the training host for the animal worlds, reads `AnimalWalkState` and `AnimalDemoChecks`.
- Tools: `tools/animal_import.py`, `tools/animal_build.py`, `animal_body` and `gait_dataset` executables, `tools/train_animal.py`, `tools/animal_eval.py`, `tools/herd_video.py`, `tools/ride_video.py`.

## Design docs

- [docs/animals.md](../../../../../animals.md): library, clips, herds, procedural walk, dataset layout
- [docs/physical-agents/reports/animal-agents.md](../../../../../physical-agents/reports/animal-agents.md): body generation, physical animals, training
- [docs/action-agents.md](../../../../../action-agents.md): orders, the sandbox
- [docs/players.md](../../../../../players.md): riding (`AnimalSteer`)
