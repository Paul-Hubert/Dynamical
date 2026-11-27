# AnimalLineup

| | |
|---|---|
| Class | `dy::AnimalLineupSys` (`src/logic/animals/animal_lineup.h`, `src/logic/animals/animal_lineup.cpp`) |
| Registered | `src/logic/animals/animal_lineup.cpp` (`registerAnimals`) — scope Host, needs renderer no |
| Params | `species` (array of ids, default all), `origin` ([x, z] of the middle of the first row; default: the most level ground within 400 m, plus 7 m in z), `camera` (bool, true), `per_row` (int, 10, at least 1), `gap` (float, 1 m), `clips` (string, `all`: every clip; a kind `walk`, `idle`, `run`, `eat`, `rest`; a clip name; `none`: matches nothing, the bind pose), `seconds` (float, 4: how long a looping clip is held), `yaw` (float, 180 degrees: facing +z) |
| Runs | host pre, before `AnimalAnimation` (scene `animals_test`) |

## Purpose

Shows the library: every animal in rows on the ground, each playing its clips one after the other.

## Behaviour

- **preinit**: storages of `Animal`, `AnimalPose`, `AnimalShow`, `Transform`.
- **init**:
  1. Selects the species (all, or the ids given; unknown ids are warned about). Nothing selected: nothing happens.
  2. Ground: the `GroundField` context, else a `TerrainField` over the `TerrainGenerator`, else heights of the
     generator's surface, else 0.
  3. Without `origin` and with a generator: `levelGround(generator, (12, 14)) + (0, 7)`, logged. `levelGround` tries a
     41 x 41 grid of points 20 m apart and keeps the one whose 5 x 5 samples vary least (plus 0.002 per metre from the
     origin of the world).
  4. With `camera`, the desktop `Camera` is put 8 m in +z of the origin, 3 m over the ground, yaw 0, pitch -0.25.
  5. Species are sorted by `max(length, height)`, small ones first, in rows of `per_row` going toward -z; each animal
     takes `max(width, 0.3 length) + gap` of the row. An entity is created per loadable species: `Transform` (on the
     ground, raised by `-min.y` when the model's feet are near y = 0, turned by `yaw`), `Animal` (species), and
     `AnimalShow` with the matching clips, the plain clip of the asked kind first. Each is logged.
- **tick(dt)**: for every `Animal` + `AnimalShow` with clips: `left -= dt`; when it runs out (or no clip plays yet),
  the next clip is played (`play(clip, 0.25 s)`, rate 1). A looping clip is held for a whole number of cycles closest
  to `seconds` (at least one); a one-shot clip for its duration plus 0.5 s.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `Transform` | component | W | emplace |
| `Animal` | component | RW | emplace; view, play(), rate |
| `AnimalShow` | component | RW | emplace; view |
| `AnimalLibrary` | context | RW | ctx; entries, find, species |
| `Camera` | context | W | ctx find; placed in init |
| `GroundField` | context | R | `std::shared_ptr<GroundField>`, init |
| `TerrainGenerator` | context | R | `std::shared_ptr<TerrainGenerator>`, init |

## Side effects

Creates one entity per species shown (kept until the scene ends). Logs the origin and the positions.

## Interactions

Before `AnimalAnimation`, which plays the clips it picks.

## Tests and scenes

No dedicated unit test; scene `animals_test`.
