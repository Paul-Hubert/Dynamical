---
title: "SandboxShape"
kind: component
generated: tools/gen_reference.py
header: "src/logic/sandbox/sandbox.h:151"
registered_as: ""
---
# SandboxShape

On the entity of a drawn body of a sandbox animal (draw mode), next to its Transform, WorldShape and ModelRef.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/sandbox/sandbox.h:151`](../../../src/logic/sandbox/sandbox.h#L151) |

## Description

Links a viewer shape to its animal; `SandboxLife` moves it to its segment every tick.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `animal` | `entt::entity` | null | the animal whose segment it draws |

## Lifecycle

Created by `makeShapes` when `Sandbox::draw` (spawn, growth); destroyed with the animal or before new shapes after a growth.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [SandboxLife](../systems/SandboxLife.md) |
| **RW** readwrite | [Sandbox](../systems/Sandbox.md), [SandboxObserve](../systems/SandboxObserve.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Sandbox](../systems/Sandbox.md) | system | World | **RW** | view, create_entity, emplace, destroy_entity | draw: the drawn bodies of an animal, replaced when it grows |
| [SandboxLife](../systems/SandboxLife.md) | system | World | **R** | view | draw: which animal a shape follows |
| [SandboxObserve](../systems/SandboxObserve.md) | system | World | **RW** | view, create_entity, emplace, destroy_entity | through populate on a RESET (draw) |

## Side effects of those systems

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

