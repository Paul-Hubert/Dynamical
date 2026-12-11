---
title: "TerrainUsers"
kind: context
generated: tools/gen_reference.py
header: "src/physics/terrain_colliders.h:30"
registered_as: ""
---
# TerrainUsers

Jolt bodies that are not RigidBody components (a ragdoll's segments) but need the terrain under them; read by WorldTerrain.

| | |
|---|---|
| Kind | context |
| Header | [`src/physics/terrain_colliders.h:30`](../../../src/physics/terrain_colliders.h#L30) |

## Description

World context variable; WorldTerrain builds one box around all of them.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `bodies` | `std::vector<JPH::BodyID>` | empty | segment bodies |

## Lifecycle

Set (`insert_or_assign`) by the humanbot and animal ragdoll factories when the world has `std::shared_ptr<TerrainColliders>`.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [WorldTerrain](../systems/WorldTerrain.md) |
| **W** write | [AgentFactory](../systems/AgentFactory.md), [AnimalFactory](../systems/AnimalFactory.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AgentFactory](../systems/AgentFactory.md) | system | World | **W** | insert_or_assign | the ragdoll's body ids, for WorldTerrain |
| [AnimalFactory](../systems/AnimalFactory.md) | system | World | **W** | emplace_or_replace | `insert_or_assign` with the ragdoll's body ids |
| [WorldTerrain](../systems/WorldTerrain.md) | system | World | **R** | find | ragdoll body ids that need the ground |

## Side effects of those systems

### [AgentFactory](../systems/AgentFactory.md)

- Reads the body file (`resources/agents/bodies/*.body.json`) and params file (`resources/agents/params/*.params.json`), hashing them (SHA-256).
- Creates 16 Jolt bodies and (dynamic) 15 swing-twist constraints; finish removes and destroys them.
- Creates WorldShape entities when `draw`.
- Draws from WorldRng during the first reset.
- Logs errors (no HumanBotSpawn; WalkRoutes without a ground field) and a warning when no spawn point is found in the slope band.

### [AnimalFactory](../systems/AnimalFactory.md)

- Reads the body file, the params file and the ranges file from disk (SHA-256 of params and ranges kept).
- Adds one Jolt body per segment and one SwingTwistConstraint per joint to the world's physics; removes them in finish.
- Creates `WorldShape` entities when `draw` is set.
- Logs an error when there is no `AnimalSpawn`; a warning when no start point is found in the slope band.
- Consumes the world's `WorldRng` stream.

### [WorldTerrain](../systems/WorldTerrain.md)

- Adds and removes static Jolt `MeshShape` bodies in the world
- Reads `./resources/mclookup.bin`
- CPU marching cubes and FastNoise2 sampling inline on the world's thread

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/logic/agents/humanbot.cpp:513`](../../../src/logic/agents/humanbot.cpp#L513) | **W** |  |
| [`src/logic/animals/animal_agent.cpp:655`](../../../src/logic/animals/animal_agent.cpp#L655) | **W** |  |

