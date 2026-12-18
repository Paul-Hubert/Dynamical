---
title: "AnimalWalkers"
kind: system
generated: tools/gen_reference.py
class: "AnimalWalkersSys"
scope: "Host"
---
# AnimalWalkers

Puts a row of library animals on the ground, each walking its own path (circle, figure of eight, weave, straight), to look at the procedural walk; optionally orbits the camera round one.

| | |
|---|---|
| Kind | system |
| Class | `AnimalWalkersSys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/logic/animals/gait_scene.h:49`](../../../src/logic/animals/gait_scene.h#L49), [`src/logic/animals/gait_scene.cpp:39`](../../../src/logic/animals/gait_scene.cpp#L39), [`src/logic/animals/gait_scene.cpp:52`](../../../src/logic/animals/gait_scene.cpp#L52), [`src/logic/animals/gait_scene.cpp:79`](../../../src/logic/animals/gait_scene.cpp#L79), [`src/logic/animals/animal_lineup.cpp:187`](../../../src/logic/animals/animal_lineup.cpp#L187) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `species` | string[] \| string | [horse_farm, deer_red, wolf_2, rhinoceros, bearbrown, lioness, cat, crow, homo_heidelbergensis_walking] | library ids; a comma separated string is accepted (scene variable); empty string or absent: the default list |
| `path` | string | circle | `circle`, `eight`, `weave` or `straight` (anything else is a circle) |
| `radius` | float | 2.5 | radius of the turns in lengths of the animal (length at least 0.3 m) |
| `speed` | float | 1 | times the speed of the animal's gait clip (0.6 lengths/s when the clip has none); without `procedural` it is also the clip's playback rate |
| `gait` | string | walk | `walk`, `trot` or `run`: the clip played (falls back to the walk) |
| `style` | object (GaitStyle) | GaitStyle defaults | the style every walker's `AnimalGait` gets |
| `procedural` | bool | true | false: no `AnimalGait`, the clip plays as it is (feet slide) |
| `origin` | [x, z] | most level ground within 400 m | middle of the row of walkers |
| `camera` | bool | true | puts the desktop camera in front of the row at init |
| `gap` | float | 3 | metres between the circles of two walkers |
| `follow` | int | -1 | n >= 0: the camera orbits the n-th walker each tick |
| `orbit` | float | 6 | degrees per second of that orbit |

## Functionality

The test bench of the procedural walk (scene `animals_gait`, docs/animals.md).

**init** (src/logic/animals/gait_scene.cpp:115). Each id is looked up in the `AnimalLibrary` (missing or walkless ones are skipped with a warning); its clip is the species' run, trot or walk role clip per `gait`, the walk when the asked one is missing. Each animal gets a circle of `radius x max(length, 0.3)` metres. Without an `origin` the row is centred on `levelGround()` (src/logic/animals/animal_lineup.cpp:35: the most level 41x41 candidate on a 20 m grid within 400 m of the world origin, by the heightfield part of the terrain). With `camera` the `Camera` is placed `widest radius + 9` m from the origin toward +Z (the walkers start heading away from it), 3.5 m over the ground, yaw 0, pitch -0.3. Then one entity per animal: `Transform` at the right side of its circle (or at the centre for a straight path), `Animal` (species, clip), `AnimalWalker` (path, radius, speed = `speed x clip.speed`), and either an `AnimalGait` with the `style` or, without `procedural`, `animal.rate = speed`. Each is logged.

**tick** (src/logic/animals/gait_scene.cpp:190). For every `Transform` + `Animal` + `AnimalWalker`, `stepWalker` (src/logic/animals/gait_scene.cpp:52) moves it: the yaw turns by `walkerCurvature` (1/r on a circle, +/-1/r alternating every loop on an eight, `sin(travelled / 1.5r)/r` on a weave, `turn` for `Free`) times the distance walked, the position advances along the heading, the height is the mean of the ground under the animal and 0.3 lengths ahead and behind, the pitch follows the slope between them (eased at 8/s, at most 0.6 rad), and the `Transform` is set (lifted by the species' sole when its feet are near y = 0). dt is clamped to 0.1 s. With `follow >= 0` the camera orbits that walker at `orbit` degrees per second, 1.9 sizes + 0.8 m away, looking at 45 % of its height.

The ground is the context's `GroundField`, else a `TerrainField` over the `TerrainGenerator`, else a level plane. `stepWalker` and `AnimalWalker` are reused by `SteeredWalk` (Free path), `GaitWalk` and the demonstrations.

## Lifecycle

### `preinit`

Creates the `Animal`, `AnimalPose`, `AnimalGait`, `AnimalWalker`, `Transform` storages (src/logic/animals/gait_scene.cpp:107).

### `init`

Resolves the species and clips, picks the ground and the origin, moves the camera, creates the walker entities (src/logic/animals/gait_scene.cpp:115).

### `tick`

Steps every walker along its path on the ground; orbits the camera round the followed one (src/logic/animals/gait_scene.cpp:190).

## Expected behaviour

- Each walker stays on its own path: a circle of radius `radius x length` around its start point minus that radius, an eight of two such loops, a weave, or a straight line along -Z.
- Walkers stand on the ground and pitch with its slope; speed over the ground is `speed x` the clip's speed.
- With `procedural=false` no `AnimalGait` is added and the clip plays at `rate = speed`, feet sliding through turns.

## Ordering

Before `AnimalAnimation` and `AnimalGait` in the scene (it moves the `Transform` they read). After `PlayerControl` when `follow` is used (it overrides the camera). Scene: `animals_gait`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Transform`](../components/Transform.md) | **RW** (readwrite) | create_entity, emplace, view, get | emplaced at init; position and rotation written each tick, rotation read on the first step, `scale.y` read; read for the followed walker |
| [`Animal`](../components/Animal.md) | **RW** (readwrite) | emplace, view, get | emplaced at init (`species`, `clip`, `rate` without procedural); read (`species`) each tick |
| [`AnimalWalker`](../components/AnimalWalker.md) | **RW** (readwrite) | emplace, view | emplaced at init; yaw, travelled, height, pitch, placed updated by `stepWalker` |
| [`AnimalGait`](../components/AnimalGait.md) | **W** (write) | emplace | emplaced with the `style` when `procedural` |
| [`AnimalPose`](../components/AnimalPose.md) | **R** (read) |  | storage created in preinit only (AnimalAnimation fills it) |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`AnimalLibrary`](../components/AnimalLibrary.md) | **RW** (readwrite) | find, emplace | Through `animalLibrary(reg)` (src/logic/animals/animal.cpp:154): emplaced and loaded from `animalsDirectory()` on first use; `species(index)` loads a species' files lazily and caches it (or marks it failed), so even a lookup mutates the cache |
| [`Camera`](../components/Camera.md) | **W** (write) | find | placed in front of the row at init (`camera`), and each tick orbits the followed walker (`follow`) |
| [`GroundField`](../components/GroundField.md) | **R** (read) | find | `std::shared_ptr<GroundField>`: the ground walkers stand on |
| [`TerrainGenerator`](../components/TerrainGenerator.md) | **R** (read) | find | `std::shared_ptr<TerrainGenerator>`: `levelGround` and the fallback `TerrainField` |

## Side effects

- Creates one entity per walker at init (never destroyed by the system)
- Logs each walker (species, clip, speed, radius, position) and warnings for unknown or walkless ids
- Moves the desktop camera

## Scenes

| Scene | Lane |
|---|---|
| `animals_gait` | host.pre |

## Tests

- AGAIT.2 to AGAIT.4 in tests/unit/animal_gait.cpp use `stepWalker`/`AnimalWalker`

## See also

- [docs/animals.md#the-procedural-walk](../../animals.md#the-procedural-walk)

