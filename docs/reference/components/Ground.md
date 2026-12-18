---
title: "Ground"
kind: component
generated: tools/gen_reference.py
header: "src/logic/components/rigid_body.h:42"
registered_as: "Ground"
---
# Ground

A flat static ground: a Jolt box whose top face is at top_y, on the STATIC layer.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/components/rigid_body.h:42`](../../../src/logic/components/rigid_body.h#L42) |
| Scene name | `Ground` |

## Description

Created as a Jolt body by `RigidBodySys` in its init and on later ticks; centred on X/Z = 0. Scene JSON: `size` (all positive), `top_y`, `friction`, `restitution`. Used by world templates through the `ground_flat` / `ground_flat_wide` prefabs.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `size` | `glm::vec3` | (150, 10, 150) | full extents, metres |
| `top_y` | `float` | 0 | height of the top face |
| `friction` | `float` | 1 |  |
| `restitution` | `float` | 0 |  |
| `body` | `uint32_t` | 0xffffffff | Jolt body id, written by RigidBodySys |

## Lifecycle

Created from scene entities; its body is removed with the component (on_destroy) or in RigidBodySys::finish.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [AgentFactory](../systems/AgentFactory.md), [Rewards](../systems/Rewards.md), [WorldView](../systems/WorldView.md) |
| **W** write | [PlayerSpawn](../systems/PlayerSpawn.md) |
| **RW** readwrite | [RigidBody](../systems/RigidBody.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AgentFactory](../systems/AgentFactory.md) | system | World | **R** | view | through `resetHumanBot` -> `applySlope` (humanbot_energy.cpp:178): `created()`, `body`, `top_y`, `size` of every flat ground box; the box's Jolt body (not the component) is tilted and lowered for the episode's slope |
| [PlayerSpawn](../systems/PlayerSpawn.md) | system | Host | **W** | create_entity, emplace | preinit, with `ground: true`: size 1200 x 10 x 1200 |
| [Rewards](../systems/Rewards.md) | system | World | **R** | view | through `resetHumanBot` -> `applySlope` (humanbot_energy.cpp:178): `created()`, `body`, `top_y`, `size` of every flat ground box; the box's Jolt body (not the component) is tilted and lowered for the episode's slope |
| [RigidBody](../systems/RigidBody.md) | system | Both | **RW** | view, get, on_destroy | static box bodies; `body` written |
| [WorldView](../systems/WorldView.md) | system | Host | **R** | view | World: `created()`, `top_y`, `size`. |

## Side effects of those systems

### [AgentFactory](../systems/AgentFactory.md)

- Reads the body file (`resources/agents/bodies/*.body.json`) and params file (`resources/agents/params/*.params.json`), hashing them (SHA-256).
- Creates 16 Jolt bodies and (dynamic) 15 swing-twist constraints; finish removes and destroys them.
- Creates WorldShape entities when `draw`.
- Draws from WorldRng during the first reset.
- Logs errors (no HumanBotSpawn; WalkRoutes without a ground field) and a warning when no spawn point is found in the slope band.

### [PlayerSpawn](../systems/PlayerSpawn.md)

- Creates the player entity (and 2 hand entities for VR), `props` box entities, and optionally a Ground entity

### [Rewards](../systems/Rewards.md)

- On a reset: teleports every ragdoll body, may change Jolt mass properties, moves the ground box's Jolt body, draws from WorldRng, logs a warning when no spawn point is found.
- Un-parks the world on reset.

### [RigidBody](../systems/RigidBody.md)

- Adds and removes Jolt bodies (box, sphere, capsule, height field)
- Rebuilds the Jolt broad phase when static geometry was added
- Logs warnings when shapes are invalid or Jolt runs out of bodies

### [WorldView](../systems/WorldView.md)

- Creates and destroys host entities.
- Generates capsule meshes and uploads them (ModelManager).

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/scene/system_registry.cpp:87`](../../../src/scene/system_registry.cpp#L87) | **RW** | JSON emplace and save |
| [`src/view/world_view.cpp`](../../../src/view/world_view.cpp) | **R** | drawn by the viewer of the worlds |

