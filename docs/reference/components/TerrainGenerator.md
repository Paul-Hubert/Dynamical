---
title: "TerrainGenerator"
kind: context
generated: tools/gen_reference.py
header: "src/logic/terrain/terrain_generator.h:14"
registered_as: ""
---
# TerrainGenerator

Density function of the marching cubes world: a FastNoise2 heightfield plus 3D noise for overhangs.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/terrain/terrain_generator.h:14`](../../../src/logic/terrain/terrain_generator.h#L14) |

## Description

Held as `std::shared_ptr<TerrainGenerator>`. Density = `base_level + height_amplitude * fbm2d(x, z) - y + overhang_amplitude * fbm3d(x, y, z)`. `generate(pos, values, mean)` fills a chunk (false without a surface), `sample(start, count, values)` any box of the sample grid (identical values to chunks), `surfaceHeight(x, z)` / `surfaceHeights` the heightfield part. Thread safe.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `seed` | `int` | 1337 |  |
| `base_level` | `float` | 60 | metres |
| `height_amplitude` | `float` | 90 | metres |
| `height_frequency` | `float` | 1/700 | per metre |
| `overhang_amplitude` | `float` | 14 | metres |
| `overhang_frequency` | `float` | 1/90 | per metre |

## Lifecycle

Emplaced by `ChunkGenerator` (host, seed 1337), `WorldTerrain` (worlds, its seed) or ground fields; EnTT keeps the first.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [AnimalGait](../systems/AnimalGait.md), [AnimalLineup](../systems/AnimalLineup.md), [AnimalWalkers](../systems/AnimalWalkers.md), [BoxRing](../systems/BoxRing.md), [CameraWalk](../systems/CameraWalk.md), [Forest](../systems/Forest.md), [HerdWatch](../systems/HerdWatch.md), [Herds](../systems/Herds.md), [ModelLineup](../systems/ModelLineup.md), [MountSpawn](../systems/MountSpawn.md), [PlayerControl](../systems/PlayerControl.md), [PlayerSpawn](../systems/PlayerSpawn.md), [SteeredWalk](../systems/SteeredWalk.md), [TerrainColliders](../systems/TerrainColliders.md), [VRControl](../systems/VRControl.md), [VegetationLineup](../systems/VegetationLineup.md) |
| **W** write | [ChunkGenerator](../systems/ChunkGenerator.md), [WorldTerrain](../systems/WorldTerrain.md) |
| **RW** readwrite | [GroundTerrain](../systems/GroundTerrain.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AnimalGait](../systems/AnimalGait.md) | system | Host | **R** | find | `std::shared_ptr<TerrainGenerator>` in `init`: a `TerrainField` is built over it when there is no `GroundField` |
| [AnimalLineup](../systems/AnimalLineup.md) | system | Host | **R** | find | `std::shared_ptr<TerrainGenerator>`: `levelGround`, fallback heights and `TerrainField` |
| [AnimalWalkers](../systems/AnimalWalkers.md) | system | Host | **R** | find | `std::shared_ptr<TerrainGenerator>`: `levelGround` and the fallback `TerrainField` |
| [BoxRing](../systems/BoxRing.md) | system | Host | **R** | get | `std::shared_ptr<TerrainGenerator>`: `surfaceHeight` under each box. |
| [CameraWalk](../systems/CameraWalk.md) | system | Host | **R** | find | `std::shared_ptr<TerrainGenerator>`: ground field, heightfield for planning, fallback height. |
| [ChunkGenerator](../systems/ChunkGenerator.md) | system | Host | **W** | emplace | `std::shared_ptr<TerrainGenerator>` (seed 1337) created in preinit |
| [Forest](../systems/Forest.md) | system | Host | **R** | find | `std::shared_ptr<TerrainGenerator>`: heightfield for the slopes of the field |
| [GroundTerrain](../systems/GroundTerrain.md) | system | World | **RW** | find, emplace | `std::shared_ptr<TerrainGenerator>`: reused or created |
| [HerdWatch](../systems/HerdWatch.md) | system | Host | **R** | find | `std::shared_ptr<TerrainGenerator>` in init: fallback `TerrainField` |
| [Herds](../systems/Herds.md) | system | Host | **R** | find | `std::shared_ptr<TerrainGenerator>`: land slope (heightfield) and fallback ground |
| [ModelLineup](../systems/ModelLineup.md) | system | Host | **R** | get | `std::shared_ptr<TerrainGenerator>`: surface height at each slot. |
| [MountSpawn](../systems/MountSpawn.md) | system | Host | **R** | find | `find<std::shared_ptr<TerrainGenerator>>()`: builds a TerrainField when there is no GroundField |
| [PlayerControl](../systems/PlayerControl.md) | system | Host | **R** | find | `std::shared_ptr<TerrainGenerator>`: surface height at the spawn and under the VR rig. |
| [PlayerSpawn](../systems/PlayerSpawn.md) | system | Host | **R** | find | `find<std::shared_ptr<TerrainGenerator>>()` in init: `surfaceHeight(x, z)` for the player and the props; 0 when absent |
| [SteeredWalk](../systems/SteeredWalk.md) | system | Host | **R** | find | `std::shared_ptr<TerrainGenerator>`: a TerrainField when there is no ground field |
| [TerrainColliders](../systems/TerrainColliders.md) | system | Host | **R** | find | `std::shared_ptr<TerrainGenerator>` used to sample cells of unloaded chunks |
| [VRControl](../systems/VRControl.md) | system | Host | **R** | find | `std::shared_ptr<TerrainGenerator>`: surface height under the rig. |
| [VegetationLineup](../systems/VegetationLineup.md) | system | Host | **R** | find | `std::shared_ptr<TerrainGenerator>`: ground heights |
| [WorldTerrain](../systems/WorldTerrain.md) | system | World | **W** | emplace, find | `std::shared_ptr<TerrainGenerator>(seed)` (an existing one is kept by EnTT); found again by the `TerrainColliders` constructor |

## Side effects of those systems

### [AnimalGait](../systems/AnimalGait.md)

- Logs the result of each gait analysis once per species and clip (`Gait : <id> / <clip> : n legs ...` or why there is no procedural walk)
- Allocates a `TerrainField` with its own `MarchingCubes` mesher, or a `PlaneField`, when the context has no ground field

### [AnimalLineup](../systems/AnimalLineup.md)

- Creates one entity per animal at init (never destroyed)
- Loads every selected species' files at init
- Logs the origin and each animal's position; warns about unknown ids
- Moves the desktop camera

### [AnimalWalkers](../systems/AnimalWalkers.md)

- Creates one entity per walker at init (never destroyed by the system)
- Logs each walker (species, clip, speed, radius, position) and warnings for unknown or walkless ids
- Moves the desktop camera

### [BoxRing](../systems/BoxRing.md)

- Creates 12 entities with dynamic Jolt bodies.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

### [CameraWalk](../systems/CameraWalk.md)

- Reads vegetation species definitions and geometry from disk (once per species, on the main thread, during routing).
- Logs the chosen line, soil/herd scores and herds watched.
- Profiler: `profile::message` at start and end, `DY_FRAME_NAMED("Walk")` frames, a `Route the walk` zone.
- Ends the process (through `Input::EXIT`) with `exit`.

### [ChunkGenerator](../systems/ChunkGenerator.md)

- Schedules taskflow jobs (FastNoise2 sampling) on worker threads
- Busy-waits for workers in deterministic runs and in finish
- Tracy plot `Chunk jobs`, zones `Generate chunk`, `Wait for the chunks`

### [Forest](../systems/Forest.md)

- Creates plant entities (Transform + Plant) and destroys them with their chunk
- Reads `./resources/<definition>` and the vegetation library index (`resources/vegetation/library.json`)
- Logs a summary, warnings for unknown species, errors for a missing generator or a bad definition
- FastNoise2 sampling (field nodes) on the main thread

### [GroundTerrain](../systems/GroundTerrain.md)

- Lazily meshes and caches terrain blocks on the CPU when the field is queried.

### [HerdWatch](../systems/HerdWatch.md)

- Moves the desktop camera (overrides PlayerControl)
- Logs the herd it chose

### [Herds](../systems/Herds.md)

- Creates and destroys animal entities as herds stream in and out around the viewer; destroys them all in finish
- Reads `resources/<definition>` (JSON) at init
- Deterministic per-cell PCG random draws seeded by `seed` and the cell
- Logs the definition summary (info), each spawned herd (debug), warnings for unusable members, errors for a bad definition

### [ModelLineup](../systems/ModelLineup.md)

- Reads the `resources/models` directory and glTF files.
- Creates entities with dynamic Jolt bodies.
- GPU uploads of the models (ModelManager).
- Logs an error (ModelManager) for each glTF that fails to load.

### [MountSpawn](../systems/MountSpawn.md)

- Creates `count` animal entities
- May load the animal library from disk
- Logs a warning when the species is missing
- Reads `./resources/mclookup.bin` when it builds a `TerrainField` (new `MarchingCubes`)

### [PlayerControl](../systems/PlayerControl.md)

- Toggles SDL relative mouse mode (global).

### [PlayerSpawn](../systems/PlayerSpawn.md)

- Creates the player entity (and 2 hand entities for VR), `props` box entities, and optionally a Ground entity

### [SteeredWalk](../systems/SteeredWalk.md)

- May load species files through `AnimalLibrary::species`.

### [TerrainColliders](../systems/TerrainColliders.md)

- Adds and removes static Jolt `MeshShape` bodies
- Runs taskflow jobs (required cells waited for, prefetched cells in the background)
- Reads `./resources/mclookup.bin` (MarchingCubes table) at construction
- Logs a warning when a mesh shape fails
- Tracy zone `Build collider cell`

### [VRControl](../systems/VRControl.md)

- Creates two hand entities with kinematic Jolt bodies (init).
- Creates a dynamic box entity with a Jolt body on each right-trigger press.
- Loads a glTF model (GPU upload by ModelManager).

### [VegetationLineup](../systems/VegetationLineup.md)

- Creates plant entities at init
- Logs every plant position
- Reads the vegetation library index on first use

### [WorldTerrain](../systems/WorldTerrain.md)

- Adds and removes static Jolt `MeshShape` bodies in the world
- Reads `./resources/mclookup.bin`
- CPU marching cubes and FastNoise2 sampling inline on the world's thread

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/view/systems/player_control.cpp:28`](../../../src/view/systems/player_control.cpp#L28) | **R** | spawn height |
| [`src/view/camera_walk.cpp:127`](../../../src/view/camera_walk.cpp#L127) | **R** | walk route heights |
| [`src/logic/agents/ground_field.cpp:135`](../../../src/logic/agents/ground_field.cpp#L135) | **RW** | GroundTerrain field (emplaces one when missing) |
| [`src/logic/animals/herd.cpp:187`](../../../src/logic/animals/herd.cpp#L187) | **R** | herds on the ground |
| [`src/view/capture.cpp:194`](../../../src/view/capture.cpp#L194) | **R** |  |

