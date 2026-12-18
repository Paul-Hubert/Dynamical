---
title: "WorldShape"
kind: component
generated: tools/gen_reference.py
header: "src/logic/agents/humanbot.h:56"
registered_as: ""
---
# WorldShape

One collision shape of a world's ragdoll segment, drawn by WorldView; its Transform and PhysicsPose follow the segment.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/agents/humanbot.h:56`](../../../src/logic/agents/humanbot.h#L56) |

## Description

Shared by the HumanBot, the animal agents and the sandbox. `half_extent` follows RigidBody's convention: box half extents; sphere (r, r, r); capsule (radius, half height of the cylinder, radius).

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `type` | `WorldShape::Type (Box, Sphere, Capsule)` | Box |  |
| `half_extent` | `glm::vec3` | (0.5, 0.5, 0.5) | metres, as RigidBody::half_extent |
| `segment` | `int` | 0 | index of the segment (ragdoll body) it belongs to |
| `local_position` | `glm::vec3` | 0 | offset in the segment's frame, m |
| `local_rotation` | `glm::quat` | identity | rotation in the segment's frame |

## Lifecycle

Created with Transform and ModelRef by AgentFactory when `draw` (one per ShapeDef), likewise by AnimalFactory and the sandbox; updated every tick by BodySync / AnimalSync; lives with the world.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [AnimalSync](../systems/AnimalSync.md), [BodySync](../systems/BodySync.md), [SandboxLife](../systems/SandboxLife.md), [WorldView](../systems/WorldView.md) |
| **W** write | [AgentFactory](../systems/AgentFactory.md), [AnimalFactory](../systems/AnimalFactory.md), [Sandbox](../systems/Sandbox.md), [SandboxObserve](../systems/SandboxObserve.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AgentFactory](../systems/AgentFactory.md) | system | World | **W** | emplace | one per collision shape when `draw` |
| [AnimalFactory](../systems/AnimalFactory.md) | system | World | **W** | emplace | only with `draw`: segment index, local pose, type and half extents of each shape |
| [AnimalSync](../systems/AnimalSync.md) | system | World | **R** | view | with `draw`: segment and local pose |
| [BodySync](../systems/BodySync.md) | system | World | **R** | view | segment and local offset of each drawn shape (only with `draw`) |
| [Sandbox](../systems/Sandbox.md) | system | World | **W** | create_entity, emplace, destroy_entity | draw: shape and grass tile entities |
| [SandboxLife](../systems/SandboxLife.md) | system | World | **R** | view | draw: segment and local pose of a shape |
| [SandboxObserve](../systems/SandboxObserve.md) | system | World | **W** | create_entity, emplace, destroy_entity | draw: the shapes of the animals, through `populate` on a RESET |
| [WorldView](../systems/WorldView.md) | system | Host | **R** | view | World: `type`, `half_extent`. |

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

### [AnimalSync](../systems/AnimalSync.md)

_None._

### [BodySync](../systems/BodySync.md)

- Emplaces PhysicsPose on drawn shape entities.

### [Sandbox](../systems/Sandbox.md)

- Reads files: the life params, `animals/bodies/<id>.body.json`, `agents/params/animal.params.json`, `<rewards>/<id>.rewards.json` (SHA-256 of the life and reward files)
- Creates and destroys entities (animals, minds, shapes, grass tiles)
- Adds and removes Jolt bodies and constraints (ragdolls, four static walls); installs a ContactListener on the PhysicsSystem
- Randomness from WorldRng
- Logs a debug line per species at init

### [SandboxLife](../systems/SandboxLife.md)

- Consumes the contact events recorded by the Jolt listener

### [SandboxObserve](../systems/SandboxObserve.md)

- On a RESET destroys and recreates every animal, ragdoll and agent
- Pushes trainer stats

### [WorldView](../systems/WorldView.md)

- Creates and destroys host entities.
- Generates capsule meshes and uploads them (ModelManager).

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/view/world_view.cpp:131`](../../../src/view/world_view.cpp#L131) | **R** | draws every world's shapes |
| [`src/logic/animals/animal_agent.cpp:673`](../../../src/logic/animals/animal_agent.cpp#L673) | **W** | animal ragdoll shapes |
| [`src/logic/sandbox/sandbox.cpp:143`](../../../src/logic/sandbox/sandbox.cpp#L143) | **W** | sandbox shapes |

