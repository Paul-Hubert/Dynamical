# AnimalAnimation

`AnimalAnimationSys` · [`src/logic/animals/animal.cpp`](../../../src/logic/animals/animal.cpp) · scope Host · renderer no · folder [src/logic/animals](../folders/src/logic/animals/README.md)

Plays the clips of every [`Animal`](../components/Animal.md): advances its clip time and cross fade, samples the clip and writes the joints and skinning matrices into its [`AnimalPose`](../components/AnimalPose.md). It is what makes a library animal move; [AnimalPass](../../../src/renderer/passes/animal_pass.cpp) draws the result.

## Behaviour

**preinit**: creates the `Animal` and `AnimalPose` storages, and calls `animalLibrary(reg)`, which emplaces the [`AnimalLibrary`](../components/AnimalLibrary.md) context variable and loads `library.json` from `animalsDirectory()` (`./resources/animals` when it has a `library.json`, else the source tree's `resources/animals`). It logs the number of animals (info), or a warning that there is no library.

**tick(dt)**, in two passes:

1. Main thread, for every entity with an `Animal`:
   - gets its species from the library (`species()` loads `species/<id>.json`, `.bin`, `.anim` the first time; a species that fails is logged once and then skipped forever);
   - an out-of-range `clip` is reset to -1 (bind pose);
   - `time += dt * rate`; while a fade runs (`fade < fade_duration`) `fade += dt` and `previous_time += dt * previous_rate`;
   - emplaces an `AnimalPose` if the entity has none.
2. Evaluation (`evaluate()`): samples the clip at `time` (looping clips wrap, others clamp; `in_place` removes the motion joint's root travel), and while fading samples the previous clip too and blends joint by joint with a smoothstep weight (`blend`: lerp of translation and scale, normalized lerp of rotation the short way round). Then computes model space matrices (`worldMatrices`) and skinning matrices (`skinMatrices` = world x inverse bind).
   When a `tf::Executor` context variable exists and there are more than 32 animals, the work is split in tasks of 16 animals and run on the executor (the call waits); otherwise it runs inline.

Entities with no loadable species keep their old pose (or none). The system never removes `AnimalPose`.

## Parameters
None.

## Components
| Component | Access | When | What for |
|---|---|---|---|
| [Animal](../components/Animal.md) | readwrite | tick | species, clip, rate read; time, fade, previous_time advanced; bad clip reset |
| [AnimalPose](../components/AnimalPose.md) | create, write | tick | emplaced on first sight; `local`, `world`, `skin` overwritten |

## Context variables
| Variable | Access | When | What for |
|---|---|---|---|
| [AnimalLibrary](../components/AnimalLibrary.md) | create, readwrite | preinit, tick | species index and loaded species (cached on first use) |
| [tf::Executor](../components/tf_Executor.md) | read | tick | optional, parallel evaluation |

## Side effects
- Reads the animal library files from disk on first use of each species (main thread).
- Logs: library size or its absence (once), an error per species that cannot be loaded.
- Runs taskflow tasks and waits for them.

## Order and dependencies
Runs after whatever sets clips and moves the animals this frame (AnimalLineup, AnimalWalkers, Herds, SteeredWalk, the mount systems) and before [AnimalGait](AnimalGait.md), which overwrites the pose of walking animals. Scenes: `animals_test`, `animals_gait`, `forest_herds`, `forest_herds_watch`, `player_horse`, `tautavel_walk`, `tautavel_walk_torch`.

## Tests
`ANIMAL.3` (advances clips, blends from the previous clip) in `tests/unit/animals.cpp`; also driven in `HERD.1`, `HERD.2`, `AGAIT.*` (`tests/unit/animal_gait.cpp`) and `ANIMAL.library`. Capture `tests/capture/lighting_animals.capture.json` (scene `animals_test`).
