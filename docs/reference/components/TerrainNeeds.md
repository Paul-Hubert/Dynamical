---
title: "TerrainNeeds"
kind: context
generated: tools/gen_reference.py
header: "src/physics/physics_sys.h:60"
registered_as: ""
---
# TerrainNeeds

Boxes of the world that need terrain colliders this frame without a dynamic RigidBody in them.

| | |
|---|---|
| Kind | context |
| Header | [`src/physics/physics_sys.h:60`](../../../src/physics/physics_sys.h#L60) |

## Description

Filled every frame (the ground under a player's legs), consumed and cleared by `TerrainColliders`.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `boxes` | `std::vector<std::pair<glm::vec3, glm::vec3>>` | empty | min, max corners, world metres |

## Lifecycle

Emplaced by the player body code on first use; emptied by TerrainColliders every tick.

## Systems that touch it

| | Systems |
|---|---|
| **RW** readwrite | [PlayerLegs](../systems/PlayerLegs.md), [TerrainColliders](../systems/TerrainColliders.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [PlayerLegs](../systems/PlayerLegs.md) | system | Host | **RW** | try_get, emplace | boxes under each player's legs pushed every frame |
| [TerrainColliders](../systems/TerrainColliders.md) | system | Host | **RW** | find | boxes taken and cleared |

## Side effects of those systems

### [PlayerLegs](../systems/PlayerLegs.md)

- Jolt ray casts at the physics rate
- Adds forces to and activates the player bodies
- Sets the collision group of the player's body (first step)

### [TerrainColliders](../systems/TerrainColliders.md)

- Adds and removes static Jolt `MeshShape` bodies
- Runs taskflow jobs (required cells waited for, prefetched cells in the background)
- Reads `./resources/mclookup.bin` (MarchingCubes table) at construction
- Logs a warning when a mesh shape fails
- Tracy zone `Build collider cell`

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/logic/player/player_body.cpp:191`](../../../src/logic/player/player_body.cpp#L191) | **W** | posts the box under the legs |

