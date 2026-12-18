---
title: "Executor"
kind: context
generated: tools/gen_reference.py
header: "src/view/game.cpp:38"
registered_as: ""
---
# Executor

The Taskflow `tf::Executor` of the host registry: the worker pool for chunk generation, collider meshing, asset loading and parallel command recording.

| | |
|---|---|
| Kind | context |
| Header | [`src/view/game.cpp:38`](../../../src/view/game.cpp#L38) |

## Description

`Game` emplaces one `tf::Executor` in the host registry's context with `std::thread::hardware_concurrency()` workers, named for the profiler by `profile::namedWorkers()` (`src/util/profile_workers.h`). Systems and renderer code fetch it with `reg.ctx().get<tf::Executor>()` and submit `tf::Taskflow`s or `async` tasks to it; work that needs Vulkan or the registry is finished on the main thread. Worlds (`World` scope systems) do not get one: they run single threaded.

## Lifecycle

Created by `Game` before the scene's systems are built (`src/view/game.cpp:38`), destroyed with the host registry at shutdown, after the systems have waited for their tasks.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [AnimalAnimation](../systems/AnimalAnimation.md), [ChunkGenerator](../systems/ChunkGenerator.md), [TerrainColliders](../systems/TerrainColliders.md), [WorldTerrain](../systems/WorldTerrain.md), [pass:animals](../systems/pass_animals.md), [pass:terrain](../systems/pass_terrain.md), [pass:vegetation](../systems/pass_vegetation.md), [renderer:Renderer](../systems/renderer_Renderer.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AnimalAnimation](../systems/AnimalAnimation.md) | system | Host | **R** | find | when present and more than 32 animals, poses are evaluated as a taskflow in batches of 16 |
| [ChunkGenerator](../systems/ChunkGenerator.md) | system | Host | **R** | get | runs the generation tasks (`silent_async`) |
| [TerrainColliders](../systems/TerrainColliders.md) | system | Host | **R** | find | parallel build of required cells, background prefetch |
| [WorldTerrain](../systems/WorldTerrain.md) | system | World | **R** | find | `tf::Executor` looked up by `TerrainColliders::update`; worlds have none, so cells are meshed inline and nothing is prefetched |
| [pass:animals](../systems/pass_animals.md) | pass |  | **R** | get | loading jobs |
| [pass:terrain](../systems/pass_terrain.md) | pass |  | **R** | find | constructor: decodes the ground textures on its workers |
| [pass:vegetation](../systems/pass_vegetation.md) | pass |  | **R** | get | silent_async loading jobs |
| [renderer:Renderer](../systems/renderer_Renderer.md) | renderer |  | **R** | get | records the two targets in parallel |

## Side effects of those systems

### [AnimalAnimation](../systems/AnimalAnimation.md)

- Reads `resources/animals/library.json` (preinit) and each species' `species/<id>.json`, `.bin` (skeleton part) and `.anim` on first use, on the main thread
- Logs the library size, or a warning when there is no library; logs an error once per species that fails to load
- Runs a taskflow on the shared executor (waited for)

### [ChunkGenerator](../systems/ChunkGenerator.md)

- Schedules taskflow jobs (FastNoise2 sampling) on worker threads
- Busy-waits for workers in deterministic runs and in finish
- Tracy plot `Chunk jobs`, zones `Generate chunk`, `Wait for the chunks`

### [TerrainColliders](../systems/TerrainColliders.md)

- Adds and removes static Jolt `MeshShape` bodies
- Runs taskflow jobs (required cells waited for, prefetched cells in the background)
- Reads `./resources/mclookup.bin` (MarchingCubes table) at construction
- Logs a warning when a mesh shape fails
- Tracy zone `Build collider cell`

### [WorldTerrain](../systems/WorldTerrain.md)

- Adds and removes static Jolt `MeshShape` bodies in the world
- Reads `./resources/mclookup.bin`
- CPU marching cubes and FastNoise2 sampling inline on the world's thread

### [pass:animals](../systems/pass_animals.md)

- Taskflow jobs reading the animal geometry and textures (AnimalLibrary directory, resources/animals)
- GPU uploads; compute dispatches (skinning) recorded in the frame's compute command buffer
- Logs loaded species, load errors, joint overflow
- Grows a GPU-only skinned vertex buffer for the shadow casters (the old one retired for NUM_FRAMES + 2 frames)
- Records indexed draws per instance and material into each target's command buffer

### [pass:terrain](../systems/pass_terrain.md)

- Reads resources/textures/grass.png and rock.jpg (legacy array, binding 0)
- Reads resources/ground/ground.json and its textures (via libraryResourceFile)
- Reads or writes ./resources/ground_relief_<mud|stones|sand>.bin (bakes the relief when stale, CPU heavy, logs the time)
- Taskflow jobs (texture decode) during construction
- GPU uploads of textures through Transfer
- Logs a warning when the ground textures are missing or a relief file cannot be written
- Descriptor writes of the material set (bindings 0-4) at construction
- Tracy zone `Decode ground texture` per decoded image
- Records one `drawIndirect` per ready chunk into each target's command buffer

### [pass:vegetation](../systems/pass_vegetation.md)

- Taskflow jobs reading the species files and textures of resources/vegetation (VegetationLibrary directory)
- GPU uploads of geometry and textures on the main thread
- Logs each loaded species, errors for species/textures that cannot load
- Records indexed draws per instance and material, and 36-vertex volume boxes, into each target's command buffer

### [renderer:Renderer](../systems/renderer_Renderer.md)

- Creates the SDL window, Vulkan instance/device, OpenXR session
- GPU submissions every frame (transfer, compute, one graphics submit), presents the swapchain, ends the OpenXR frame
- Taskflow: two recording tasks a frame
- Waits on fences (blocks when the GPU or the monitor is slower)
- Logs an error for unknown pass names

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/view/game.cpp:38`](../../../src/view/game.cpp#L38) | **W** | emplaces it |

