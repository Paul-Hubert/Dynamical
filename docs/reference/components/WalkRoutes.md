---
title: "WalkRoutes"
kind: component
generated: tools/gen_reference.py
header: "src/logic/agents/walk_routes.h:22"
registered_as: "WalkRoutes"
---
# WalkRoutes

Where a walker's episodes go on uneven ground: spawn points and target directions are drawn until the ground along the path stays in a slope band.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/agents/walk_routes.h:22`](../../../src/logic/agents/walk_routes.h#L22) |
| Scene name | `WalkRoutes` |

## Description

On the HumanBotSpawn entity. Scene JSON in degrees (`up`, `down`, `across` each in (0, 80)), `length` > 0, `spawn_radius` >= 0, tries >= 1. Used by `measureRoute`, `inBand`, `drawDirection`, `drawStart` (walk_routes.cpp).

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `up` | `float` | 0.349066 (20 deg) | steepest climb along a path, rad |
| `down` | `float` | 0.122173 (7 deg) | steepest descent, rad |
| `across` | `float` | 0.209440 (12 deg) | steepest slope across, rad |
| `length` | `float` | 12 | m of path ahead that must stay in the band |
| `half_width` | `float` | 1 | m to each side that must too |
| `clear` | `float` | 1.5 | m around a spawn point no steeper than the least of the three |
| `centre` | `glm::vec2` | 0 | x, z spawn area centre |
| `spawn_radius` | `float` | 1000 | m |
| `direction_tries` | `int` | 96 | golden-angle directions tried from a point |
| `spawn_tries` | `int` | 20000 | points tried for a spawn |

## Lifecycle

From the scene (`humanbot_terrain_world`, `ik_demo_world`); copied into HumanBot::routes by AgentFactory; read by GaitRoutes.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [AgentFactory](../systems/AgentFactory.md), [AnimalFactory](../systems/AnimalFactory.md), [GaitRoutes](../systems/GaitRoutes.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AgentFactory](../systems/AgentFactory.md) | system | World | **R** | try_get | on the spawn entity: copied into `bot.routes` (terrain walker) |
| [AnimalFactory](../systems/AnimalFactory.md) | system | World | **R** | try_get | on the spawn entity (terrain worlds): copied into the bot for start points and headings |
| [GaitRoutes](../systems/GaitRoutes.md) | system | World | **R** | all_of, get | slope band and spawn area |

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

### [GaitRoutes](../systems/GaitRoutes.md)

- Destroys and (through GaitFootIK next tick) recreates the leg IK entities at each route.
- Draws from WorldRng.
- Logs a warning when no route is found.

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/logic/animals/animal_agent.cpp:651`](../../../src/logic/animals/animal_agent.cpp#L651) | **R** | animal walkers on terrain |

