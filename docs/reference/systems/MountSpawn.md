# MountSpawn

| | |
|---|---|
| Class | `dy::MountSpawnSys` (`src/logic/player/mount.h`, `src/logic/player/mount.cpp`) |
| Registered | `src/logic/player/mount.cpp` (`registerMounts`) — scope Host, needs renderer no |
| Params | `species` (string, `"horse"`); `count` (int, 3); `position` ([x, z], [4, -6]); `spacing` (float, 3): m along +X; `yaw` (float, 90): degrees |
| Runs | host pre; work at init only. Needs `AnimalAnimation` (and `AnimalGait` for the procedural walk) after it in the scene |

## Purpose

A few animals of the library standing in a row at the spawn, to get on. Once ridden they are steered by `SteeredWalk`.

## Behaviour

- **preinit**: creates the `Animal`, `AnimalPose`, `AnimalGait`, `Transform` storages.
- **init**:
  1. Finds the species in the library (`animalLibrary`, loaded on first use); missing: warning log, nothing spawned.
  2. Ground: the `std::shared_ptr<GroundField>` context variable, else a `TerrainField` over the `TerrainGenerator` with a
     fresh `MarchingCubes`, else none (y = 0).
  3. For i in 0..count: at `(x + spacing i, z)`, y = top of the ground there; a species whose model origin is near its feet
     (|min.y| < 0.2 of its height) is lifted by `-min.y`. Entity with `Transform` (yaw + 25° x (i % 3 - 1)), `Animal` (species,
     idle clip or the walk, time 0.7 i so they do not move in step), `AnimalGait`.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `AnimalLibrary` | context | RW | ctx (`animalLibrary`) |
| `TerrainGenerator` | context | R | ctx find (`std::shared_ptr`) |
| `GroundField` | context | R | ctx find (`std::shared_ptr`) |
| `Transform` | component | W | create, emplace |
| `Animal` | component | W | emplace |
| `AnimalGait` | component | W | emplace |

## Side effects

Creates `count` entities at init; a warning log when the species is missing.

## Interactions

`Mountables` makes them rideable; `AnimalAnimation`, `AnimalGait`, `SteeredWalk` animate them.

## Tests and scenes

Scene `player_horse`; capture `tests/capture/player_horse.capture.json`. The mount unit tests build their own animals.
