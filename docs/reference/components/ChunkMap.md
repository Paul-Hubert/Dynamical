---
title: "ChunkMap"
kind: context
generated: tools/gen_reference.py
header: "src/logic/terrain/chunk.h:74"
registered_as: ""
---
# ChunkMap

Chunk coordinates to chunk entity, for the chunks currently loaded.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/terrain/chunk.h:74`](../../../src/logic/terrain/chunk.h#L74) |

## Description

`get(pos)` returns `entt::null` for a missing chunk. Chunks marked `ChunkDestroying` are no longer in it.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `chunks` | `std::unordered_map<glm::ivec3, entt::entity, IVec3Hash>` | empty |  |

## Lifecycle

Emplaced by `ChunkManager` preinit, maintained by it.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [TerrainColliders](../systems/TerrainColliders.md), [WorldTerrain](../systems/WorldTerrain.md) |
| **RW** readwrite | [ChunkManager](../systems/ChunkManager.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [ChunkManager](../systems/ChunkManager.md) | system | Host | **RW** | emplace, get | emplaced in preinit; chunks added on creation, erased when tagged for destruction |
| [TerrainColliders](../systems/TerrainColliders.md) | system | Host | **R** | find | finds the chunk of a cell |
| [WorldTerrain](../systems/WorldTerrain.md) | system | World | **R** | find | looked up by `TerrainColliders::makeJob`; worlds have none, so cells are generated |

## Side effects of those systems

### [ChunkManager](../systems/ChunkManager.md)

- Creates chunk entities (`ChunkC`) every frame as the viewers move
- Marks far chunks for destruction (destroyed by `Terrain`)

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

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/physics/terrain_colliders.cpp:63`](../../../src/physics/terrain_colliders.cpp#L63) | **R** | find the loaded chunk of a collider cell |

