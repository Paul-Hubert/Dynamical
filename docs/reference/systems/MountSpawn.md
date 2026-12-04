# MountSpawn

`MountSpawnSys` · [`src/logic/player/mount.cpp`](../../../src/logic/player/mount.cpp) · scope Host · renderer no · folder [src/logic/player](../folders/src/logic/player/README.md)

Puts a few animals of one library species standing in a row on the ground near the spawn, to get on. They are plain kinematic library animals: `AnimalAnimation` plays their idle clip, and once ridden `SteeredWalk` walks them.

## Behaviour

**Constructor.** Reads the parameters; `position` only when it is an array of two numbers.

**preinit.** Creates the storages of `Animal`, `AnimalPose`, `AnimalGait`, `Transform`.

**init.**
1. Looks the species up in the `AnimalLibrary` (emplaced if missing). Not found: logs a warning and makes nothing.
2. Ground: the `std::shared_ptr<GroundField>` context variable when present, else a `TerrainField` over the `TerrainGenerator` (with a new `MarchingCubes`) when there is one, else none (y = 0).
3. A species whose model's lowest point is within 20% of its height of the origin is "grounded": it is lifted by `-min.y` so its feet are on the ground.
4. For `i` in 0 .. count-1: at `(position.x + spacing x i, ground top, position.y)`, yaw `yaw + 25 x (i % 3 - 1)` degrees; `Transform`, `Animal` (species, idle clip or else walk, `time = 0.7 x i` so they are not in step), `AnimalGait`.

**tick.** Nothing.

## Parameters

| Param | Default | Meaning |
|---|---|---|
| `species` | `"horse"` | library id |
| `count` | `3` | animals |
| `position` | `[4, -6]` | `[x, z]` of the first |
| `spacing` | `3` | m along +X between them |
| `yaw` | `90` | degrees |

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [Transform](../components/Transform.md) | create | init | place |
| [Animal](../components/Animal.md) | create | init | species, clip, time |
| [AnimalGait](../components/AnimalGait.md) | create | init | procedural walk |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [AnimalLibrary](../components/AnimalLibrary.md) | create, read | init | the species |
| [GroundField](../components/GroundField.md) | read | init | `std::shared_ptr<GroundField>`: ground height |
| [TerrainGenerator](../components/TerrainGenerator.md) | read | init | `std::shared_ptr<TerrainGenerator>`: ground when there is no `GroundField` |

## Side effects

- Creates `count` entities. Logs a warning when the species is missing.

## Order and dependencies

- Needs `AnimalAnimation` after it in the scene (poses), `AnimalGait` for the procedural walk, `Mountables` to make them rideable, `SteeredWalk` to walk them.
- Reads the terrain generator in init: after the terrain systems that create it.
- Scenes: `player_horse`.

## Tests

No unit test. Capture `tests/capture/player_horse.capture.json`.
