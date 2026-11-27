# AnimalAnimation

| | |
|---|---|
| Class | `dy::AnimalAnimationSys` (`src/logic/animals/animal.h`, `src/logic/animals/animal.cpp`) |
| Registered | `src/logic/animals/animal_lineup.cpp` (`registerAnimals`) — scope Host, needs renderer no |
| Params | none |
| Runs | host pre, after whatever moves the animals and picks their clips (`Herds`, `AnimalLineup`, `AnimalWalkers`, `SteeredWalk`), before `AnimalGait` and before the renderer's `AnimalPass` |

## Purpose

Plays the clip of every `Animal`: advances its time, cross fades from the clip it comes from, and writes its
`AnimalPose` (local joint poses, model space matrices, skinning matrices).

## Behaviour

- **preinit**: creates the `Animal` and `AnimalPose` storages and calls `animalLibrary(reg)`, which emplaces the
  `AnimalLibrary` context variable and loads `library.json` from `animalsDirectory()` (`./resources/animals` when it
  has a `library.json`, else the source tree's `resources/animals` when `DY_SOURCE_RESOURCES` is defined). Without a
  library the entries are empty and a warning is logged.
- **tick(dt)**, for every entity with an `Animal`:
  1. `library.species(animal.species)`; a species that is out of range or fails to load (logged once, then remembered
     as failed) is skipped: the entity gets no pose.
  2. A clip index past the species' clips is reset to `-1` (the bind pose).
  3. `time += dt * rate`; while `fade < fade_duration`, `fade += dt` and `previous_time += dt * previous_rate`.
  4. `AnimalPose` is emplaced when missing.
  5. The pose is evaluated (`evaluate()`): the clip is sampled at `time` (looping clips wrap, others hold their ends;
     linear interpolation of keys, normalized lerp of rotations the short way round); with `in_place` the clip's root
     motion is taken out of its motion joint. During a fade the previous clip is sampled too and blended with a
     smoothstep weight `t = fade / fade_duration`. Then `world` (parents first) and `skin = world * inverse_bind`.
- Evaluation runs on the `tf::Executor` context variable in batches of 16 when there are more than 32 animals, and
  waits for the taskflow; otherwise on the main thread. Each task has its own scratch pose, and writes only its own
  `AnimalPose`, so the work is race free.
- Clips of kind walk, trot or run are always loops (the species loader forces it).
- `Animal::play(next, seconds)` (called by other systems) does nothing when `next` is already playing; otherwise it
  saves the current clip, time and rate as `previous*`, resets `fade`, and starts `next` at time 0.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Animal` | component | RW | view: time, fade, previous_time advanced; out of range clip reset |
| `AnimalPose` | component | W | try_get / emplace; local, world, skin rewritten |
| `AnimalLibrary` | context | RW | ctx find / emplace (preinit); species loaded on first use |
| `Executor` | context | R | `tf::Executor`, optional |

## Side effects

- Reads `resources/animals/library.json` once, and `species/<id>.json`, `.bin` (skeleton part) and `.anim` on first
  use of a species. Errors are logged, never thrown.
- Logs the library size (info) or its absence (warning).
- Runs a taskflow and blocks on it.

## Interactions

- Systems that choose clips (`Herds`, `AnimalLineup`, `SteeredWalk`, `AnimalWalkers` at init) must run before it;
  `AnimalGait` must run after it: it bends and plants the pose this system writes and sets `Animal::rate` for the next
  frame.
- `AnimalPass` (renderer) uploads `AnimalPose::skin`. Riders and mounts read `AnimalPose::world`.

## Tests and scenes

`ANIMAL.1` to `ANIMAL.3`, `ANIMAL.library` (`tests/unit/animals.cpp`), `HERD.*`, `AGAIT.*`
(`tests/unit/animal_gait.cpp`).
