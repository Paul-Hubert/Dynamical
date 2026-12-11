---
title: "src/logic/animals"
kind: folder
generated: tools/gen_reference.py
---
# `src/logic/animals/`

The animals of the Tautavel library in the engine, in two families. **Kinematic animals** (host registry): an `Animal` plays baked clips (`AnimalAnimation`), a procedural walk bends and plants them (`AnimalGait`), and scene systems place and move them (`Herds`, `HerdWatch`, `AnimalLineup`, `AnimalWalkers`, plus `SteeredWalk` for ridden animals); `AnimalPass` draws them. **Physical animals** (world registries, for training): any animal whose walk clip `analyseGait` can read gets a generated ragdoll body (`animal_body`), an RL agent `AnimalBot` with its systems (`animal_agent`), a walk command process shared with its demonstrations (`gait_walk`, `gait_dataset`), and a host proxy that riders can steer (`steer`).

## How it fits together

**Data.** `tools/animal_import.py` + `tools/animal_build.py` generate `resources/animals/` (git ignored): `library.json` (index) and per species `species/<id>.json` (skeleton, materials, lods, clips, role clips), `.bin` (36-byte `AnimalVertex`es, indices, inverse bind and rest pose) and `.anim` (keys). `AnimalLibrary` (context, `animalLibrary(reg)`) loads species on first use into `AnimalSpecies`, which samples clips (`sample`), composes joints (`worldMatrices`) and skins (`skinMatrices`). Model space: metres, Y up, looking down -Z, feet near y = 0.

**Kinematic pipeline, per frame (host `pre`):** placement systems (`AnimalLineup` rows of every species, `AnimalWalkers` animals on test paths, `Herds` world-anchored streamed herds, `SteeredWalk` (steer.cpp) animals steered by a rider, `MountSpawn` in logic/player) emplace `Transform` + `Animal` (+ `AnimalGait`, `AnimalWalker`, `HerdAnimal`, `AnimalShow`), move the `Transform` over the ground (`GroundField`, else `TerrainField` over the `TerrainGenerator`) and choose clips with `Animal::play`; then `AnimalAnimation` advances clips and writes `AnimalPose` (taskflow); then `AnimalGait` turns gait clips into the procedural walk (`analyseGait` once per clip, cached in `GaitModels`; `proceduralWalk` per frame) and sets the clip rate; the renderer's `AnimalPass` draws `Transform` + `Animal` + `AnimalPose` and fills `AnimalStats`. `HerdWatch` and `CameraWalk` (src/view) move the camera using `HerdStats` / `HerdSys*`. All six of this folder's kinematic systems plus `SteeredWalk`/`AnimalBotSteer` are registered by `registerAnimals()` / `registerAnimalSteer()`.

**Physical pipeline (world scope, docs/physical-agents/reports/animal-agents.md):** `animal_body.exe` (tools) calls `generateAnimalBody` on the library mesh, clips and gait model and writes `resources/animals/bodies/<id>.body.json`. In a training world `AnimalFactory` builds the ragdoll from `AnimalSpawn` on the shared ragdoll code (logic/agents/ragdoll), `AnimalTask` drives a `WalkCommand` (gait_walk) drawn from `GaitRanges` (gait_dataset), `AnimalDrive@act` applies actions, `AnimalSync`, `AnimalTermination`, `AnimalRewards@observe`, `AnimalObservation@observe`, `AnimalEpisode@observe` close the loop through `AgentIO`; `AnimalGaitPlayer` plays `proceduralWalk` on the kinematic body to record GAIL demonstrations, `AnimalChecks` verifies them. The procedural walk is the bridge between the two families: `GaitWalk` runs exactly what `AnimalAnimation` + `AnimalWalkers` + `AnimalGait` do, without a registry. In the host, `AnimalBotSteer` (steer.cpp) mirrors a world's ragdoll as an `AnimalBotProxy` so a rider can steer it with `AnimalSteer`.

**Entry points:** scenes `animals_test`, `animals_gait`, `forest_herds`, `forest_herds_watch`, `tautavel_walk`, `player_horse`, `player_deer`, `animal_*`; tools `herd_video.py`, `train_animal.py`, `gait_dataset` and `animal_body` executables. Tests: `ANIMAL.*`, `HERD.*` (tests/unit/animals.cpp), `AGAIT.*` (tests/unit/animal_gait.cpp), `AA.*` (tests/unit/animal_agents.cpp).

## Files

| File | Role |
|---|---|
| [`animal.cpp`](../../../src/logic/animals/animal.cpp) | Library loading (`library.json`, species json/bin/anim, geometry with range checks), clip sampling and blending, joint and skin matrices, `Animal::play`, `AnimalAnimation` (taskflow pose evaluation) |
| [`animal.h`](../../../src/logic/animals/animal.h) | Library data types (`AnimalVertex`, `JointPose`, `AnimalClip`, `AnimalMaterial`, `AnimalLod`, `AnimalSpecies`), the `AnimalLibrary` context variable, components `Animal` and `AnimalPose`, `AnimalStats`, `AnimalAnimationSys`, `evaluate` |
| [`animal_agent.cpp`](../../../src/logic/animals/animal_agent.cpp) | Ragdoll build, drives, observations, rewards, episodes, soft ground, demonstration recording and checks for any `AnimalBot`; registers the world systems and `AnimalSpawn` |
| [`animal_agent.h`](../../../src/logic/animals/animal_agent.h) | Physical animal agents (detailed by another agent): `AnimalParams`, `AnimalSpawn` (registered component), `AnimalBot` (world context or component), orders and `AnimalMode`, rating, the world systems AnimalFactory, AnimalDrive, AnimalSync, AnimalTask, AnimalTermination, AnimalRewards, AnimalObservation, AnimalEpisode, AnimalSoftGround, AnimalGaitPlayer (`AnimalWalkState`), AnimalChecks (`AnimalDemoChecks`) |
| [`animal_body.cpp`](../../../src/logic/animals/animal_body.cpp) | The body generator and loader (`resources/animals/bodies/<id>.body.json`) |
| [`animal_body.h`](../../../src/logic/animals/animal_body.h) | Physical bodies (detailed by another agent): `AnimalBodyOptions` (overrides), `generateAnimalBody` (bodies, shapes, masses, joint axes, limits, drives from the library mesh and gait), the loaded `AnimalBody` |
| [`animal_lineup.cpp`](../../../src/logic/animals/animal_lineup.cpp) | `AnimalLineup` (rows of every species cycling clips, scene animals_test), `levelGround`, and `registerAnimals()` registering AnimalAnimation, AnimalGait, AnimalWalkers, AnimalLineup, HerdWatch, Herds |
| [`animal_lineup.h`](../../../src/logic/animals/animal_lineup.h) | `AnimalShow` component, `AnimalLineupSys`, `levelGround()` (most level place within 400 m) |
| [`gait.cpp`](../../../src/logic/animals/gait.cpp) | `analyseGait` (legs and stances read from a clip with no knowledge of the animal), `GaitStyle` JSON, `proceduralWalk` (body bent along the path, bank, feet planted and swung, soft ground, CCD leg IK), `AnimalGait` system |
| [`gait.h`](../../../src/logic/animals/gait.h) | Procedural walk types: `GaitLeg`, `GaitModel`, `GaitStyle` (17 parameters), `AnimalGait` component, `GaitStyleOverride` and `GaitModels` context variables, `analyseGait`, `proceduralWalk`, `AnimalGaitSys` |
| [`gait_dataset.cpp`](../../../src/logic/animals/gait_dataset.cpp) | Range parsing and the demonstration writer (`<species>_<gait>.json` + `.bin`, used by the `gait_dataset` tool and AGAIT.5) |
| [`gait_dataset.h`](../../../src/logic/animals/gait_dataset.h) | (detailed by another agent) `GaitRanges` (distributions over styles, speeds, turns, idle/run), `GaitDemoOptions`/`GaitDemoResult`, `writeGaitDemos` |
| [`gait_scene.cpp`](../../../src/logic/animals/gait_scene.cpp) | Path following on the ground (`stepWalker`), `AnimalWalkers` system (scene animals_gait, camera orbit) |
| [`gait_scene.h`](../../../src/logic/animals/gait_scene.h) | `AnimalWalker` component (path kinds), `walkerCurvature`, `stepWalker`, `AnimalWalkersSys` |
| [`gait_walk.cpp`](../../../src/logic/animals/gait_walk.cpp) | Implementation of the walk command process and `GaitWalk` |
| [`gait_walk.h`](../../../src/logic/animals/gait_walk.h) | (detailed by another agent) `WalkCommand` (speed/turn/heading drawn from `GaitRanges`, shared by the task and the demonstrations), `drawCommand`/`startCommand`/`stepCommand`/`commandKind`, `drawStyle`, `GaitWalk` (one procedural walker without a registry) |
| [`herd.cpp`](../../../src/logic/animals/herd.cpp) | Definition parsing, deterministic per-cell herds, streaming around the viewer, herd and member behaviour (grazing, travelling, separation, trunk avoidance, ground following, letting steered animals go), `HerdWatch` camera |
| [`herd.h`](../../../src/logic/animals/herd.h) | Herd definition types (`HerdKind`, `HerdParams`, `HerdDefinition`), `HerdAnimal` component, `HerdInfo`/`HerdStats`, `HerdSys` (also the `HerdSys*` context variable), `HerdWatchSys` |
| [`steer.cpp`](../../../src/logic/animals/steer.cpp) | `SteeredWalk` and `AnimalBotSteer` systems, `registerAnimalSteer()` |
| [`steer.h`](../../../src/logic/animals/steer.h) | Riding interface (detailed by another agent): `AnimalSteer` (heading, speed, run), `SteeredWalk` + `SteeredWalkSys` (kinematic animals walk where steered), `AnimalBotProxy` + `AnimalBotSteerSys` (host stand-in of a world's physical animal), `AnimalSkin` tag, `headingOf` |

## Systems implemented here

- [AnimalAnimation](../systems/AnimalAnimation.md): Advances the clip of every `Animal` by the frame time and writes its `AnimalPose` (local joints, model-space joint matrices, skinning matrices), in parallel on the taskflow executor.
- [AnimalBotSteer](../systems/AnimalBotSteer.md): Host side of a physical animal: makes one `AnimalBotProxy` entity per world with an `AnimalBot` (Transform + AnimalPose of the ragdoll), and turns the proxy's `AnimalSteer` into the bot's `WalkCommand` within its trained ranges.
- [AnimalChecks](../systems/AnimalChecks.md): Measures the quality of a recorded demonstration (joint-limit excess, lowest point, would-be falls, stretch, foot slide, observation jumps, heading flips, speed error, command kinds) into the `AnimalDemoChecks` context variable.
- [AnimalDrive](../systems/AnimalDrive.md): Act phase: turns the policy's action (8 values per joint) into the gains, target orientation and target angular velocity of every joint motor of the ragdoll.
- [AnimalEpisode](../systems/AnimalEpisode.md): Observe phase: publishes `done` / `truncated` to the trainer, closes the episode record and schedules the reset.
- [AnimalFactory](../systems/AnimalFactory.md): Builds the world's physical animal (`AnimalBot` context variable) from the scene's `AnimalSpawn`: loads body, params and ranges, makes the Jolt ragdoll, configures the agent's I/O and starts the first episode.
- [AnimalGait](../systems/AnimalGait.md): The procedural walk: animals with an `AnimalGait` that play a walk, trot or run clip get their pose bent along the curve of their path and their feet planted on the ground by leg IK; it also sets the clip's playback rate so the steps match the speed over the ground.
- [AnimalGaitPlayer](../systems/AnimalGaitPlayer.md): Demonstrations: plays the procedural walk (`GaitWalk`) of the animal's clip on its kinematic ragdoll, following a `WalkCommand` drawn by the same process as the physical animal's task, for GAIL recordings.
- [AnimalLineup](../systems/AnimalLineup.md): Lays the animals of the library out in rows on the ground, smallest in front, each cycling through its clips (scene `animals_test`).
- [AnimalObservation](../systems/AnimalObservation.md): Observe phase: snapshots the command and order for the next window and writes the stacked observation (previous frame + current frame) and the order sensor.
- [AnimalRewards](../systems/AnimalRewards.md): Observe phase: resets the episode when asked, otherwise rates the decision window (progress along the command, with orders the head and mode rewards), writes the reward and the training statistics.
- [AnimalSoftGround](../systems/AnimalSoftGround.md): Soft ground: adds a drag force to every segment inside the soft layer over the hard ground, full sideways, a part upwards, none downwards.
- [AnimalSync](../systems/AnimalSync.md): After `PhysicsStep`: reads every segment's position, rotation and velocities from Jolt into the `AnimalBot`, computes finite-difference origin velocities, and moves the drawn shape entities.
- [AnimalTask](../systems/AnimalTask.md): Advances the walk command (`WalkCommand`: speed, turn, heading drawn from `GaitRanges`) of a dynamic animal each tick, steering toward route headings on terrain and redrawing the order (mode, head offsets) when the animal has orders.
- [AnimalTermination](../systems/AnimalTermination.md): Ends the dynamic animal's episode by a fall (trunk too low, or a body other than a foot / lower leg on the ground) or truncates it by time or lost route.
- [AnimalWalkers](../systems/AnimalWalkers.md): Puts a row of library animals on the ground, each walking its own path (circle, figure of eight, weave, straight), to look at the procedural walk; optionally orbits the camera round one.
- [HerdWatch](../systems/HerdWatch.md): Moves the desktop camera round a herd at standing height, for videos of the herds (`tools/herd_video.py`, scene `forest_herds_watch`).
- [Herds](../systems/Herds.md): World-anchored herds of library animals that spawn around the viewer, graze, travel to new places within range of their home, keep apart and round tree trunks, stand on the ground and lean with it.
- [SteeredWalk](../systems/SteeredWalk.md): Walks kinematic animals that carry an `AnimalSteer` (a rider's heading and speed) over the ground, easing speed and turn, and plays their idle / walk / run clip.

## Components and context types defined here

- [`Animal`](../components/Animal.md) (component): An animal of the library, next to a `Transform`: which species, which clip it plays and where in it, with a cross fade from the previous clip.
- [`AnimalBot`](../components/AnimalBot.md) (context): The physical animal of a world: its body, params, ranges, ragdoll parts, per-segment state, command, order, episode bookkeeping and recording state.
- [`AnimalBotProxy`](../components/AnimalBotProxy.md) (component): Host-side stand-in for the physical animal of a world: its Transform is the animal's model space at the trunk, with an AnimalPose of its joints.
- [`AnimalDemoChecks`](../components/AnimalDemoChecks.md) (context): Quality measures of a recorded demonstration, accumulated by `AnimalChecks`.
- [`AnimalGait`](../components/AnimalGait.md) (component): On an animal that walks procedurally whenever it plays a walk, trot or run clip: the style of its walk and the state of its feet.
- [`AnimalLibrary`](../components/AnimalLibrary.md) (context): Context variable: the index of the generated animal library (`resources/animals/library.json`) and a cache of the species loaded from it.
- [`AnimalPose`](../components/AnimalPose.md) (component): The pose of an animal this frame: its joints relative to their parents, in model space, and the skinning matrices.
- [`AnimalShow`](../components/AnimalShow.md) (component): On an animal of the lineup (scene `animals_test`): the clips it plays one after the other.
- [`AnimalSkin`](../components/AnimalSkin.md) (tag): Marks an `Animal` that is only the skin drawn over a world's ragdoll, not an animal to meet.
- [`AnimalSpawn`](../components/AnimalSpawn.md) (component): Scene entity asking the world for its physical animal: which body, params and ranges, and how it moves.
- [`AnimalStats`](../components/AnimalStats.md) (context): Context variable written by `AnimalPass` each frame: how many animals there are, drawn, their triangles and joints, species loaded and loading.
- [`AnimalSteer`](../components/AnimalSteer.md) (component): What someone (a rider) asks of an animal: a heading, a speed and whether to run.
- [`AnimalWalkState`](../components/AnimalWalkState.md) (context): The procedural walk (and run) played on a kinematic animal for the demonstrations.
- [`AnimalWalker`](../components/AnimalWalker.md) (component): An animal that walks a path of its own (straight, circle, figure of eight, weave, or free), moved over the ground by `stepWalker`.
- [`GaitModels`](../components/GaitModels.md) (context): Context variable: the gait models (`GaitModel`: legs, stance phases, speed, anchors) of the species' gait clips, analysed by `analyseGait` on first use.
- [`GaitStyleOverride`](../components/GaitStyleOverride.md) (context): Context variable: when `on`, every animal with an `AnimalGait` walks with this style (the debug menu's "One walk for all").
- [`HerdAnimal`](../components/HerdAnimal.md) (component): On each animal of a herd: which herd kind and cell it belongs to, whether it is walking and how fast.
- [`HerdStats`](../components/HerdStats.md) (context): Context variable written by `Herds` every tick: counts of herds and animals and a `HerdInfo` per herd.
- [`HerdSys`](../components/HerdSys.md) (context): Context variable `HerdSys*`: the scene's `Herds` system itself, so others can ask what herd a cell has without spawning it.
- [`SteeredWalk`](../components/SteeredWalk.md) (component): The walk over the ground of a steered kinematic animal.

