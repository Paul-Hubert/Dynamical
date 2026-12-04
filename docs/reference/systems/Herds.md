# Herds

`HerdSys` · [`src/logic/animals/herd.cpp`](../../../src/logic/animals/herd.cpp) · scope Host · renderer no · folder [src/logic/animals](../folders/src/logic/animals/README.md)

Herds of library animals that graze and move on over the terrain (docs/animals.md). The world is cut in square cells; each cell has one herd or none, decided only by the definition, the seed and the land, so a place has the same herd whenever the viewer comes back. Herds within `radius` of the viewer are spawned as entities and despawned when they get far. Animals walk at their walk clip's speed, turn at a limited rate, keep off each other and off tree trunks, stand on the ground and lean with its slope.

## Behaviour

**Constructor**: keeps the params; reads `centre`, `procedural`, `style`.

**preinit**: creates the storages of `Animal`, `AnimalPose`, `HerdAnimal`, `AnimalSteer`, `SteeredWalk`, `AnimalGait`, `Transform`, `Plant`; emplaces [`HerdStats`](../components/HerdStats.md); stores `this` as the `HerdSys*` context variable ([HerdSys](../components/HerdSys.md)).

**init**:
1. Reads the definition: the `definition` param as an object, or the file `./resources/<definition>` (default `herds/tautavel.herds.json`). The params `seed`, `cell`, `density`, `radius`, `range`, `max_slope`, `graze` override the file's. `HerdDefinition::parse` drops members the library lacks or that have no walk (warnings) and kinds left empty. A failure (missing file, bad JSON, `where` not `any|open|edge|forest`, cell under 10 m) is logged as an error and the system stays idle.
2. Ground: `std::shared_ptr<GroundField>`, else a `TerrainField` over `std::shared_ptr<TerrainGenerator>`, else a level plane. Keeps `std::shared_ptr<ForestField>` when present. Logs the definition (info).

**tick(dt)** (dt capped at 0.1 s; nothing without kinds):
1. Viewer: the `centre` param, else the [`Camera`](../components/Camera.md) context variable's x, z (else the origin).
2. Despawns herds whose centre is further than `radius + 0.4 x cell` from the viewer.
3. Every 0.5 s, scans the cells within `radius`: a cell without a live herd is described (`describe()`), and spawned when its home is within `radius` (debug log). `describe()`: a PCG state hashed from the seed and the cell; a roll against `density`; a weighted pick of the kind; up to 10 tries of a home in the inner 70% of the cell that `suits` the kind (land slope at most `max_slope` over 6 m by the heightfield; with a forest, cover < 0.25 for `open`, 0.1..0.8 for `edge`, > 0.6 for `forest`); count in `count`; members' species by weight, scale in `scale` x the member's scale, slot in a disc of `0.55 x spacing x sqrt(count)` kept `0.7 x spacing` apart when possible. Every draw is made whether the herd is kept or not.
4. Spawn: per member an entity with `Transform` (position, yaw, uniform scale), `Animal` (idle clip, else walk, time offset), [`HerdAnimal`](../components/HerdAnimal.md) and, when `procedural`, an [`AnimalGait`](../components/AnimalGait.md) with `style`.
5. Trunks: when the count of `Plant` entities changed (at most twice a second), rebuilds an 8 m grid of trunks from plants 2.5 m and taller (`VegetationLibrary` heights), radius `min(0.15 + 0.015 x height, 0.6)`.
6. Per herd: at rest, a timer runs out (5..15 s retries) and a new destination is drawn within `range` of home, at least `3 x extent + 10` m away, on land that suits and with no slope over `max_slope + 6` on the way. Travelling, the centre moves at the slowest member's 0.85 x walk speed, a quarter of it when the members lag; on arrival the herd grazes `graze` seconds.
7. Per member: a member with `AnimalSteer` or `SteeredWalk` is let go (its position is read from its `Transform`, its `HerdAnimal` marked not moving). Otherwise: when standing, a timer picks the next idle or eat clip (eat twice as likely, not while travelling; clips without root motion and with 8 frames or more) and sometimes a new spot near its slot; it starts moving when it is further than its reach from its spot, stops near it; steering adds pushes away from the other members and around trunks (and never inside one); yaw turns at a rate set by its length; speed eases toward the walk speed scaled by alignment, arrival and catching up; the height and pitch follow the ground as in `stepWalker`. Moving members play the walk clip (rate by speed unless `AnimalGait` sets it). Writes `Transform` and `HerdAnimal`.
8. Rewrites `HerdStats`: counts and one `HerdInfo` per herd (centre on the ground, extent, travelling).

**finish**: despawns every herd.

Despawn destroys the member entities, except members being steered (`AnimalSteer` or `SteeredWalk`): those only lose `HerdAnimal` and live on their own.

## Parameters
| Param | Default | Meaning |
|---|---|---|
| `definition` | `"herds/tautavel.herds.json"` | path under `./resources/`, or the definition object |
| `seed` | 1 | herd randomness |
| `cell` | 180 | metres per cell (at least 10) |
| `density` | 0.7 | part of the cells with a herd |
| `radius` | 420 | herds this close to the viewer exist |
| `range` | 140 | how far from home a herd goes |
| `max_slope` | 18 | degrees of land herds keep off |
| `graze` | `[20, 60]` | seconds a herd stays before it moves on |
| `centre` | camera | `[x, z]` used as the viewer |
| `procedural` | true | members get an `AnimalGait` |
| `style` | `GaitStyle()` | their gait style |

## Components
| Component | Access | When | What for |
|---|---|---|---|
| [Transform](../components/Transform.md) | create, readwrite, destroy | tick, finish | members placed every tick; read on steered members |
| [Animal](../components/Animal.md) | create, readwrite, destroy | tick, finish | clip choice (`play`) and rate |
| [HerdAnimal](../components/HerdAnimal.md) | create, readwrite, remove, destroy | tick, finish | moving, speed; removed from steered members on despawn |
| [AnimalGait](../components/AnimalGait.md) | create, read, destroy | tick, finish | emplaced when procedural; tested to leave the rate alone |
| [AnimalSteer](../components/AnimalSteer.md) | read | tick | a steered member is let go |
| [SteeredWalk](../components/SteeredWalk.md) | read | tick | same |
| [Plant](../components/Plant.md) | read | tick | trunks to avoid |
| [AnimalPose](../components/AnimalPose.md) | destroy | tick, finish | with the members it destroys |

## Context variables
| Variable | Access | When | What for |
|---|---|---|---|
| [HerdStats](../components/HerdStats.md) | create, write | preinit, tick | herds of the frame |
| [HerdSys](../components/HerdSys.md) | create | preinit | `HerdSys*` for HerdWatch and CameraWalk |
| [AnimalLibrary](../components/AnimalLibrary.md) | create, readwrite | init, tick | species, sizes, walk speeds |
| [TerrainGenerator](../components/TerrainGenerator.md) | read | init, tick | land slope, fallback heights |
| [GroundField](../components/GroundField.md) | read | init | preferred ground |
| [ForestField](../components/ForestField.md) | read | init, tick | cover for `where` |
| [Camera](../components/Camera.md) | read | tick | the viewer |
| [VegetationLibrary](../components/VegetationLibrary.md) | read | tick | plant heights for trunks |

## Side effects
- Reads the herd definition file at init.
- Creates and destroys entities as the viewer moves; destroys any other component on them too (e.g. `Mountable`).
- Deterministic randomness per cell (PCG hashed from seed and cell), not `std::rand` and not the world RNG.
- Logs: info at init, debug per herd spawned, warnings from parsing, error on a bad definition.

## Order and dependencies
After `ChunkGenerator` and `Forest` (needs the terrain generator and forest field in the context, and `Plant` entities for trunks) and after `PlayerControl` (camera). Before [AnimalAnimation](AnimalAnimation.md) and [AnimalGait](AnimalGait.md). In `player_horse`, `MountSteering` and [SteeredWalk](SteeredWalk.md) take members away. Scenes: `forest_herds`, `forest_herds_watch`, `player_horse`, `tautavel_walk`, `tautavel_walk_torch`.

## Tests
`HERD.1` (same herds for a seed, on the ground, no faster than the walk, kept apart) and `HERD.2` (lets go of a steered animal, takes it back, leaves it behind) in `tests/unit/animals.cpp`.
