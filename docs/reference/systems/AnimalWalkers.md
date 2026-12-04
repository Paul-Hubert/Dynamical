# AnimalWalkers

`AnimalWalkersSys` · [`src/logic/animals/gait_scene.cpp`](../../../src/logic/animals/gait_scene.cpp) · scope Host · renderer no · folder [src/logic/animals](../folders/src/logic/animals/README.md)

A test bench for the procedural walk (scene `animals_gait`): a row of animals side by side, each walking its own path (circle, figure of eight, weave or straight) over the ground at the speed of its clip. With `procedural` the animals get an [`AnimalGait`](../components/AnimalGait.md) so [AnimalGait](AnimalGait.md) plants their feet; without it they play the clip as it is.

## Behaviour

**Constructor**: reads the params. `species` is an array of ids, or a comma separated string (a scene variable).

**preinit**: creates the `Animal`, `AnimalPose`, `AnimalGait`, `AnimalWalker`, `Transform` storages.

**init**:
1. Default species when none given: `horse_farm, deer_red, wolf_2, rhinoceros, bearbrown, lioness, cat, crow, homo_heidelbergensis_walking`.
2. Ground: `std::shared_ptr<GroundField>` context variable, else a `TerrainField` over `std::shared_ptr<TerrainGenerator>`, else a level plane.
3. For each id: skipped with a warning when the library does not have it or it has no walk. The clip is the `run`, `trot` or `walk` role (by `gait`), falling back to the walk. Each animal's path radius is `radius x max(length, 0.3)`.
4. Without `origin` and with a terrain generator, the origin is `levelGround()`: the most level spot within 400 m of the world origin, on a 20 m grid, by the heightfield.
5. With `camera` and a [`Camera`](../components/Camera.md) context variable, puts the camera behind the row (`widest + 9` m back, 3.5 m up, pitch -0.3).
6. Creates one entity per animal along +x, `gap` metres apart: `Transform` (on the right of its circle, or at its x for a straight path), `Animal` (species, clip), [`AnimalWalker`](../components/AnimalWalker.md) (path, radius, speed = `speed x clip speed`, or `0.6 x length` m/s when the clip has no speed), and an `AnimalGait` with `style` when `procedural`; otherwise `animal.rate = speed`. Logs one info line per animal.

**tick(dt)** (dt capped at 0.1 s):
1. For each entity with `Transform`, `Animal`, `AnimalWalker`: `stepWalker()` turns the yaw by the path's curvature x speed x dt, moves forward, sets the height to the mean of the ground at the animal and 0.3 lengths ahead and behind, and eases the pitch to the slope (clamped to +-0.6 rad). Feet-grounded species (|min.y| under 20% of height) are lifted by their `min.y`.
2. With `follow >= 0` and a `Camera`, orbits the camera round that walker at `orbit` degrees a second, at 1.9 x size + 0.8 m, looking at 45% of its height.

## Parameters
| Param | Default | Meaning |
|---|---|---|
| `species` | the nine above | ids, array or `"a,b,c"` |
| `path` | `"circle"` | `circle`, `eight`, `weave`, `straight` (anything else: circle) |
| `radius` | 2.5 | in lengths of the animal |
| `speed` | 1 | times the clip's speed |
| `gait` | `"walk"` | `walk`, `trot`, `run` |
| `style` | `GaitStyle()` | GaitStyle object given to every animal |
| `procedural` | true | false: the clip as it is, rate = speed |
| `origin` | level ground search | `[x, z]` |
| `camera` | true | place the camera at init |
| `gap` | 3 | metres between two paths |
| `follow` | -1 | index of the walker the camera orbits |
| `orbit` | 6 | degrees a second |

## Components
| Component | Access | When | What for |
|---|---|---|---|
| [Transform](../components/Transform.md) | create, readwrite | init, tick | created; moved over the ground |
| [Animal](../components/Animal.md) | create, read | init, tick | species and clip at init; species read each tick |
| [AnimalWalker](../components/AnimalWalker.md) | create, readwrite | init, tick | path state |
| [AnimalGait](../components/AnimalGait.md) | create | init | procedural walk, with `style` |

## Context variables
| Variable | Access | When | What for |
|---|---|---|---|
| [AnimalLibrary](../components/AnimalLibrary.md) | create, readwrite | init, tick | species and their sizes |
| [TerrainGenerator](../components/TerrainGenerator.md) | read | init | ground fallback, level ground search |
| [GroundField](../components/GroundField.md) | read | init | preferred ground |
| [Camera](../components/Camera.md) | readwrite | init, tick | placed at init, orbits with `follow` |

## Side effects
- Creates one entity per species found; never destroys them.
- Logs warnings for missing species or species without a walk, and an info line per walker.

## Order and dependencies
Before [AnimalAnimation](AnimalAnimation.md) and [AnimalGait](AnimalGait.md) in the scene. Overrides the camera after `PlayerControl` when `follow` is set. Scene: `animals_gait` (params from scene variables).

## Tests
No test runs the system. `stepWalker` is used by `AGAIT.2`..`AGAIT.4` (`tests/unit/animal_gait.cpp`) and by [SteeredWalk](SteeredWalk.md).
