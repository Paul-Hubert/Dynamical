# AnimalLineup

`AnimalLineupSys` · [`src/logic/animals/animal_lineup.cpp`](../../../src/logic/animals/animal_lineup.cpp) · scope Host · renderer no · folder [src/logic/animals](../folders/src/logic/animals/README.md)

Puts the animals of the library in rows on the ground, small ones in front, each playing its selected clips one after the other: a showroom to look at the library and its clips (scene `animals_test`).

## Behaviour

**preinit**: creates the `Animal`, `AnimalPose`, [`AnimalShow`](../components/AnimalShow.md), `Transform` storages.

**init**:
1. Selection: every library entry, or the `species` ids (unknown ones are warned about). Nothing selected: nothing happens.
2. Ground: `std::shared_ptr<GroundField>` if present, else a `TerrainField` over `std::shared_ptr<TerrainGenerator>`; no plane fallback (heights are then 0, or `surfaceHeight` of the generator).
3. Without `origin` and with a generator: `levelGround(generator, (12, 14)) + (0, 7)`, logged.
4. With `camera` and a [`Camera`](../components/Camera.md) context variable: the camera is put 8 m in front of the origin (+z), 3 m over the ground, yaw 0, pitch -0.25.
5. Sorts by `max(length, height)` and lays out rows of `per_row` animals, each row centred on `origin.x`, rows going toward -z. Each animal's width is `max(width, 0.3 x length) + gap`.
6. For each species that loads: an entity with `Transform` (on the ground, lifted by `-min.y` when the feet are near the model's origin, rotated by `yaw` degrees about +y), `Animal` (species) and `AnimalShow` whose clips are every clip when `clips` is `"all"`, or those whose kind or name equals `clips`; the plain clip of that kind (walk, idle, run, eat, rest roles) goes first. Logs one info line per animal.

**tick(dt)**: for each entity with `Animal` and `AnimalShow` with a non-empty list: counts down `left`; when it runs out (or the animal has no clip yet) moves to the next clip (wrapping), `play(clip, 0.25)`, `rate = 1`. A looping clip is held for a whole number of loops close to `seconds` (at least one); a one-shot clip for its duration + 0.5 s. An empty list leaves the animal in its bind pose.

## Parameters
| Param | Default | Meaning |
|---|---|---|
| `species` | all | array of ids |
| `origin` | level ground search (else `(0, -12)`) | `[x, z]` of the middle of the first row |
| `camera` | true | place the camera in front of the first row |
| `per_row` | 10 | animals per row (at least 1) |
| `gap` | 1 | metres between two animals and two rows |
| `clips` | `"all"` | `all`, a kind (`walk`, `idle`, `run`, `eat`, `rest`), a clip name, or `none` (matches nothing: bind pose) |
| `seconds` | 4 | how long a looping clip is held |
| `yaw` | 180 | degrees about +y (180: facing +z, toward the camera) |

## Components
| Component | Access | When | What for |
|---|---|---|---|
| [Transform](../components/Transform.md) | create | init | place on the ground |
| [Animal](../components/Animal.md) | create, readwrite | init, tick | species; `play()` and `rate` |
| [AnimalShow](../components/AnimalShow.md) | create, readwrite | init, tick | the clip list and its timer |

## Context variables
| Variable | Access | When | What for |
|---|---|---|---|
| [AnimalLibrary](../components/AnimalLibrary.md) | create, readwrite | init, tick | entries, species loaded at init |
| [TerrainGenerator](../components/TerrainGenerator.md) | read | init | level ground search, heights |
| [GroundField](../components/GroundField.md) | read | init | heights |
| [Camera](../components/Camera.md) | write | init | position, yaw, pitch |

## Side effects
- Creates one entity per selected species that loads (all 58 by default); loads every selected species from disk at init.
- Logs origin, one line per animal, warnings for unknown ids.

## Order and dependencies
Before [AnimalAnimation](AnimalAnimation.md) in the scene; after `ChunkGenerator` is fine (it uses the generator's heightfield directly). Scene: `animals_test`.

## Tests
No unit test. Capture `tests/capture/lighting_animals.capture.json` uses scene `animals_test`.
