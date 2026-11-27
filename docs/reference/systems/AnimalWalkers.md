# AnimalWalkers

| | |
|---|---|
| Class | `dy::AnimalWalkersSys` (`src/logic/animals/gait_scene.h`, `src/logic/animals/gait_scene.cpp`) |
| Registered | `src/logic/animals/animal_lineup.cpp` (`registerAnimals`) — scope Host, needs renderer no |
| Params | `species` (array of ids, or a comma separated string from a scene variable; default `horse_farm, deer_red, wolf_2, rhinoceros, bearbrown, lioness, cat, crow, homo_heidelbergensis_walking`), `path` (string, `circle`; `eight`, `weave`, `straight`; anything else is a circle), `radius` (float, 2.5: in lengths of the animal), `speed` (float, 1: times the speed of the gait clip), `gait` (string, `walk`; `trot`, `run`, falling back to the walk), `style` (GaitStyle object, defaults), `procedural` (bool, true), `origin` ([x, z]; default: `levelGround` within 400 m), `camera` (bool, true), `gap` (float, 3 m), `follow` (int, -1: the index of the walker the camera orbits), `orbit` (float, 6 degrees a second) |
| Runs | host pre, before `AnimalAnimation` and `AnimalGait` (scene `animals_gait`) |

## Purpose

A test bench of the procedural walk: animals side by side, each walking its own path over the ground.

## Behaviour

- **preinit**: storages of `Animal`, `AnimalPose`, `AnimalGait`, `AnimalWalker`, `Transform`.
- **init**:
  1. Ground: `GroundField` context, else a `TerrainField` over the `TerrainGenerator`, else a `PlaneField`.
  2. For each id: species from the library (warning and skipped when missing); clip = the run / trot / walk asked for,
     the walk when the species has not that one; skipped with a warning without a walk. Its path radius is
     `radius * max(length, 0.3)`.
  3. Without `origin` and with a terrain generator, the origin is `levelGround` for a box as wide as the row.
  4. With `camera`, the desktop `Camera` is put `widest + 9` m behind the row, 3.5 m over the ground, pitch -0.3.
  5. One entity per walker, left to right: `Transform` on the right of its circle (at the centre for straight paths),
     `Animal` (species, clip), `AnimalWalker` (path, radius, speed = `speed` times the clip's speed, or 0.6 lengths a
     second when the clip does not move), and `AnimalGait` with the style when procedural, else `Animal::rate = speed`.
     Each is logged.
- **tick(dt)** (`dt` clamped to 0.1 s): `stepWalker` for every `Transform` + `Animal` + `AnimalWalker`: the heading
  turns by the path's curvature (`walkerCurvature`: 1/r, the two loops of an eight, a sine weave, or `turn` for Free),
  the position advances, the height is the mean of the ground at the animal and 0.3 lengths ahead and behind, the
  pitch follows the slope (clamped to 0.6 rad, eased at 8 per second), and the feet stand on the ground for species
  whose bounds start near y = 0. With `follow` in range, the camera orbits that walker at `1.9 size + 0.8` m, aiming
  at 0.45 of its height.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Transform` | component | RW | emplace; view, get (followed walker) |
| `Animal` | component | RW | emplace (init); const view, get (tick) |
| `AnimalWalker` | component | RW | emplace; view |
| `AnimalGait` | component | W | emplace when procedural |
| `AnimalLibrary` | context | RW | ctx; find, species, entries |
| `Camera` | context | RW | ctx find; placed in init, orbit in tick |
| `GroundField` | context | R | `std::shared_ptr<GroundField>`, init |
| `TerrainGenerator` | context | R | `std::shared_ptr<TerrainGenerator>`, init |

## Side effects

Creates one entity per walker (kept until the scene ends). Logs each walker and warnings.

## Interactions

Before `AnimalAnimation` and `AnimalGait`; `PlayerControl` before it is overridden on the camera when `follow` is set.

## Tests and scenes

No unit test drives the system; `stepWalker` and the procedural walk are covered by `AGAIT.*`.
