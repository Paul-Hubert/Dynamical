# SteeredWalk

| | |
|---|---|
| Class | `dy::SteeredWalkSys` (`src/logic/animals/steer.h`, `src/logic/animals/steer.cpp`) |
| Registered | `src/logic/animals/steer.cpp` (`registerAnimalSteer`) — scope Host, needs renderer no |
| Params | `response` (float, 2.5 per second: how fast the speed follows the one asked), `turn` (float, 2.2 rad/s for an animal a metre long) |
| Runs | host pre, after the systems that steer (`Mounting`, `MountSteering`) and `Herds`, before `AnimalAnimation` and `AnimalGait` (scene `player_horse`) |

## Purpose

Walks kinematic animals that someone steers (a rider): entities with an `AnimalSteer` and a `Transform`, and no
`AnimalBotProxy`, go along the heading and at the speed asked, on the ground, turning at a limited rate, and play
their idle, walk or run clip by speed.

## Behaviour

- **preinit**: storages of `AnimalSteer`, `SteeredWalk`, `HerdAnimal`, `AnimalBotProxy`, `Animal`, `AnimalGait`,
  `Transform`.
- **init**: ground = `GroundField` context, else `TerrainField` over the `TerrainGenerator`, else `PlaneField`.
- **tick(dt)** (`dt` clamped to 0.1 s; nothing for `dt <= 0`):
  1. Newly steered entities (`AnimalSteer` + `Transform`, without `SteeredWalk` or `AnimalBotProxy`) get a
     `SteeredWalk`: a Free `AnimalWalker` at the speed its `HerdAnimal` had (0 without one), the heading and height of
     its `Transform`, placed.
  2. For every `SteeredWalk` + `Transform`:
     - Size: length = the library entry's length (at least 0.1) times the scale; sole = `min.y * scale` for species
       whose feet are near y = 0.
     - Speed: a critically damped spring toward the asked speed (0 without `AnimalSteer`):
       `acceleration += (r^2 (wanted - speed) - 2 r acceleration) dt`, so the acceleration itself has no jump
       (a rider is not thrown); never negative.
     - Turn: only while a speed is asked, `2.5 * angle error` clamped to `clamp(turn / max(length, 0.3), 0.6, 4)`
       rad/s, eased at 6 per second; the walker's `turn` is that rate over the speed (0 under 0.02 m/s).
     - `stepWalker` moves the `Transform` over the ground (see `AnimalWalkers`).
     - Clip: idle; walk over a tenth of the walk clip's speed; run (or trot) once `running`: set when a run is asked
       and the speed is over half of it, cleared when no run is asked and the speed is under 1.25 times the last walk
       asked. `play(clip, 0.35 s)`; rate 1 for the idle, else speed over clip speed in [0.5, 1.8] unless the entity has
       an `AnimalGait` (which sets the rate).
     - Without `AnimalSteer` and under 0.02 m/s, the entity is marked halted.
  3. Halted entities lose their `SteeredWalk` (so `Herds` takes them back).

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `AnimalSteer` | component | R | view; try_get |
| `SteeredWalk` | component | RW | emplace; view; remove |
| `Transform` | component | RW | view; get; written by stepWalker |
| `AnimalBotProxy` | component | R | view exclude |
| `HerdAnimal` | component | R | try_get: starting speed |
| `Animal` | component | RW | try_get; play(), rate |
| `AnimalGait` | component | R | all_of |
| `AnimalLibrary` | context | RW | ctx find; species() may load |
| `GroundField` | context | R | `std::shared_ptr<GroundField>`, init |
| `TerrainGenerator` | context | R | `std::shared_ptr<TerrainGenerator>`, init |

## Side effects

None outside the components.

## Interactions

- `Mounting` / `MountSteering` emplace, write and remove `AnimalSteer`; `Herds` lets go of an animal while it has
  `AnimalSteer` or `SteeredWalk`.
- `AnimalAnimation` and `AnimalGait` after it play and plant the clip it picks.
- Proxies of physical animals are left to `AnimalBotSteer`.

## Tests and scenes

`HERD.2` (`tests/unit/animals.cpp`), `MOUNT.2` to `MOUNT.5` (`tests/unit/mount.cpp`).
