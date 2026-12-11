---
title: "ChunkForest"
kind: component
generated: tools/gen_reference.py
header: "src/logic/vegetation/forest.h:105"
registered_as: ""
---
# ChunkForest

On a chunk: the plants Forest put on it; they are destroyed with the chunk.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/vegetation/forest.h:105`](../../../src/logic/vegetation/forest.h#L105) |

## Description

Its presence marks a chunk as planted (even with no plant).

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `plants` | `std::vector<entt::entity>` | empty | plant entities |

## Lifecycle

Emplaced by `Forest`; its on_destroy hook (Forest) destroys the plants.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [CameraWalk](../systems/CameraWalk.md) |
| **W** write | [Terrain](../systems/Terrain.md) |
| **RW** readwrite | [Forest](../systems/Forest.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [CameraWalk](../systems/CameraWalk.md) | system | Host | **R** | view | Exclude filter: planted chunks. |
| [Forest](../systems/Forest.md) | system | Host | **RW** | view, emplace, get, on_destroy | marks a planted chunk and lists its plants; on_destroy destroys them |
| [Terrain](../systems/Terrain.md) | system | Host | **W** | destroy_entity | destroyed with the chunk: Forest's hook destroys the plants |

## Side effects of those systems

### [CameraWalk](../systems/CameraWalk.md)

- Reads vegetation species definitions and geometry from disk (once per species, on the main thread, during routing).
- Logs the chosen line, soil/herd scores and herds watched.
- Profiler: `profile::message` at start and end, `DY_FRAME_NAMED("Walk")` frames, a `Route the walk` zone.
- Ends the process (through `Input::EXIT`) with `exit`.

### [Forest](../systems/Forest.md)

- Creates plant entities (Transform + Plant) and destroys them with their chunk
- Reads `./resources/<definition>` and the vegetation library index (`resources/vegetation/library.json`)
- Logs a summary, warnings for unknown species, errors for a missing generator or a bad definition
- FastNoise2 sampling (field nodes) on the main thread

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
| [`src/view/camera_walk.cpp:552`](../../../src/view/camera_walk.cpp#L552) | **R** | waits until every chunk is planted |

