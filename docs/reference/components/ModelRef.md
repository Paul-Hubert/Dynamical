---
title: "ModelRef"
kind: component
generated: tools/gen_reference.py
header: "src/logic/components/model_ref.h:12"
registered_as: "ModelRef"
---
# ModelRef

A glTF model (path under resources/) and colour to draw at the entity's Transform, in a form headless code can carry.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/components/model_ref.h:12`](../../../src/logic/components/model_ref.h#L12) |
| Scene name | `ModelRef` |

## Description

Headless and world code (BoxDrop, agents, sandbox) put it on bodies; the viewer of the worlds (`WorldView`) draws them, taking `color` (an empty path is a shape drawn from the body). `dynamical`'s own entities use `ModelRenderable` instead. Scene JSON requires `path`.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `path` | `std::string` | "" | model path under resources/ |
| `color` | `glm::vec4` | (1, 1, 1, 1) | RGBA tint |

## Lifecycle

Emplaced by scene entities, BoxDrop, humanbot/animal agents, sandbox; removed with the entity.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [WorldView](../systems/WorldView.md) |
| **W** write | [AgentFactory](../systems/AgentFactory.md), [AnimalFactory](../systems/AnimalFactory.md), [BoxDrop](../systems/BoxDrop.md), [Sandbox](../systems/Sandbox.md), [SandboxObserve](../systems/SandboxObserve.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [AgentFactory](../systems/AgentFactory.md) | system | World | **W** | emplace | colour of the drawn shape (path empty) |
| [AnimalFactory](../systems/AnimalFactory.md) | system | World | **W** | emplace | only with `draw`: empty model, a colour per segment |
| [BoxDrop](../systems/BoxDrop.md) | system | World | **W** | emplace | primitive model and colour for the viewer (`WorldView`) |
| [Sandbox](../systems/Sandbox.md) | system | World | **W** | create_entity, emplace, destroy_entity | draw: colour of shapes and tiles |
| [SandboxObserve](../systems/SandboxObserve.md) | system | World | **W** | create_entity, emplace, destroy_entity | draw: the shapes of the animals, through `populate` on a RESET |
| [WorldView](../systems/WorldView.md) | system | Host | **R** | try_get | World: `color`. |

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

### [BoxDrop](../systems/BoxDrop.md)

- Creates `count` entities at init
- Consumes the world RNG stream

### [Sandbox](../systems/Sandbox.md)

- Reads files: the life params, `animals/bodies/<id>.body.json`, `agents/params/animal.params.json`, `<rewards>/<id>.rewards.json` (SHA-256 of the life and reward files)
- Creates and destroys entities (animals, minds, shapes, grass tiles)
- Adds and removes Jolt bodies and constraints (ragdolls, four static walls); installs a ContactListener on the PhysicsSystem
- Randomness from WorldRng
- Logs a debug line per species at init

### [SandboxObserve](../systems/SandboxObserve.md)

- On a RESET destroys and recreates every animal, ragdoll and agent
- Pushes trainer stats

### [WorldView](../systems/WorldView.md)

- Creates and destroys host entities.
- Generates capsule meshes and uploads them (ModelManager).

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/scene/system_registry.cpp:152`](../../../src/scene/system_registry.cpp#L152) | **RW** | JSON emplace and save |
| [`src/view/world_view.cpp:105`](../../../src/view/world_view.cpp#L105) | **R** | colour of the drawn body |

