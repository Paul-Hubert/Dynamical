---
title: "ChunkGenerated"
kind: tag
generated: tools/gen_reference.py
header: "src/logic/terrain/chunk.h:63"
registered_as: ""
---
# ChunkGenerated

Generation is done: the chunk holds a ChunkVolume or a ChunkEmpty.

| | |
|---|---|
| Kind | tag |
| Header | [`src/logic/terrain/chunk.h:63`](../../../src/logic/terrain/chunk.h#L63) |

## Lifecycle

Added by `ChunkGenerator` on collection; destroyed with the chunk.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [CameraWalk](../systems/CameraWalk.md), [DebugMenu](../systems/DebugMenu.md) |
| **W** write | [Terrain](../systems/Terrain.md) |
| **RW** readwrite | [ChunkGenerator](../systems/ChunkGenerator.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [CameraWalk](../systems/CameraWalk.md) | system | Host | **R** | view | Through `terrainReady` (exclude filter). |
| [ChunkGenerator](../systems/ChunkGenerator.md) | system | Host | **RW** | view, emplace | excluded from the candidate view; added when a job is collected |
| [DebugMenu](../systems/DebugMenu.md) | system | Host | **R** | view | Count of generated chunks. |
| [Terrain](../systems/Terrain.md) | system | Host | **W** | destroy_entity | destroyed with the chunk |

## Side effects of those systems

### [CameraWalk](../systems/CameraWalk.md)

- Reads vegetation species definitions and geometry from disk (once per species, on the main thread, during routing).
- Logs the chosen line, soil/herd scores and herds watched.
- Profiler: `profile::message` at start and end, `DY_FRAME_NAMED("Walk")` frames, a `Route the walk` zone.
- Ends the process (through `Input::EXIT`) with `exit`.

### [ChunkGenerator](../systems/ChunkGenerator.md)

- Schedules taskflow jobs (FastNoise2 sampling) on worker threads
- Busy-waits for workers in deterministic runs and in finish
- Tracy plot `Chunk jobs`, zones `Generate chunk`, `Wait for the chunks`

### [DebugMenu](../systems/DebugMenu.md)

- ImGui window `Dynamical`.
- Creates torch entities and dynamic boxes with Jolt bodies on demand; destroys torch entities on demand.
- Loads `resources/models/box.gltf` through `ModelManager` on first use (model entity, GPU upload; error logged if missing).

### [Terrain](../systems/Terrain.md)

- GPU allocations (VMA) and Vulkan pipeline/descriptor creation
- Records compute dispatches, buffer updates and copies into the frame's compute command buffer
- Reads `./resources/mclookup.bin` and `./resources/shaders/marchingcubes.comp.glsl.spv`
- Destroys chunk entities
- Logs `Terrain : out of chunk slots`
- Tracy zone `Mesh chunks`, GPU zone `Marching cubes`, plot `Chunks meshed`

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/view/capture.cpp:212`](../../../src/view/capture.cpp#L212) | **R** | captures wait for every chunk to be generated |

