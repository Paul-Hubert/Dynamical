---
title: "SandboxMind"
kind: component
generated: tools/gen_reference.py
header: "src/logic/sandbox/sandbox.h:156"
registered_as: ""
---
# SandboxMind

On the entity of an animal's mind (action agent), next to its AgentIO.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/sandbox/sandbox.h:156`](../../../src/logic/sandbox/sandbox.h#L156) |

## Description

The mind is a separate entity so that the animal can hold two agents (walker and mind).

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `animal` | `entt::entity` | null | the animal it decides for |
| `phase` | `int` | 0 | decides on windows where (window + phase) % mind_every == 0 |
| `fresh` | `bool` | true | next observation starts its episode (reward 0) |

## Lifecycle

Created with the animal by `spawnSandboxAnimal`; destroyed by `Sandbox` at the window after the animal's death was reported, or with the animal.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [SandboxHeuristic](../systems/SandboxHeuristic.md) |
| **RW** readwrite | [Sandbox](../systems/Sandbox.md), [SandboxObserve](../systems/SandboxObserve.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Sandbox](../systems/Sandbox.md) | system | World | **RW** | view, create_entity, emplace, destroy_entity | mind entity created with the animal, destroyed at its death |
| [SandboxHeuristic](../systems/SandboxHeuristic.md) | system | World | **R** | view | the mind's animal |
| [SandboxObserve](../systems/SandboxObserve.md) | system | World | **RW** | get, create_entity, emplace, destroy_entity | fresh, phase; mind entities replaced on a RESET |

## Side effects of those systems

### [Sandbox](../systems/Sandbox.md)

- Reads files: the life params, `animals/bodies/<id>.body.json`, `agents/params/animal.params.json`, `<rewards>/<id>.rewards.json` (SHA-256 of the life and reward files)
- Creates and destroys entities (animals, minds, shapes, grass tiles)
- Adds and removes Jolt bodies and constraints (ragdolls, four static walls); installs a ContactListener on the PhysicsSystem
- Randomness from WorldRng
- Logs a debug line per species at init

### [SandboxHeuristic](../systems/SandboxHeuristic.md)

_None._

### [SandboxObserve](../systems/SandboxObserve.md)

- On a RESET destroys and recreates every animal, ragdoll and agent
- Pushes trainer stats

