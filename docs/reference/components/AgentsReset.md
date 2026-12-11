---
title: "AgentsReset"
kind: context
generated: tools/gen_reference.py
header: "src/logic/agents/agent_io.h:97"
registered_as: ""
---
# AgentsReset

World flag of worlds whose agents are components: the host asks every agent for a fresh start at the next Observe phase.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/agents/agent_io.h:97`](../../../src/logic/agents/agent_io.h#L97) |

## Description

Its presence tells the host the world has (component) agents before any exists. `requested` is set by the host on RESET and consumed by the world's agent systems.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `requested` | `bool` | false | a RESET is pending |

## Lifecycle

Emplaced in preinit by the systems of component agents (`Pursuit`, the sandbox).

## Systems that touch it

| | Systems |
|---|---|
| **W** write | [Pursuit](../systems/Pursuit.md), [Sandbox](../systems/Sandbox.md) |
| **RW** readwrite | [PursuitObserve](../systems/PursuitObserve.md), [SandboxObserve](../systems/SandboxObserve.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Pursuit](../systems/Pursuit.md) | system | World | **W** | find, emplace | emplaced in preinit when missing |
| [PursuitObserve](../systems/PursuitObserve.md) | system | World | **RW** | find | the trainer's RESET: cleared after repopulating |
| [Sandbox](../systems/Sandbox.md) | system | World | **W** | find, emplace | emplaced in preinit when missing |
| [SandboxObserve](../systems/SandboxObserve.md) | system | World | **RW** | find | the trainer's RESET |

## Side effects of those systems

### [Pursuit](../systems/Pursuit.md)

- Creates and destroys entities (dots)
- Randomness from the world's `WorldRng`

### [PursuitObserve](../systems/PursuitObserve.md)

- On a RESET destroys every dot and creates new ones
- Pushes trainer stats on the agents

### [Sandbox](../systems/Sandbox.md)

- Reads files: the life params, `animals/bodies/<id>.body.json`, `agents/params/animal.params.json`, `<rewards>/<id>.rewards.json` (SHA-256 of the life and reward files)
- Creates and destroys entities (animals, minds, shapes, grass tiles)
- Adds and removes Jolt bodies and constraints (ragdolls, four static walls); installs a ContactListener on the PhysicsSystem
- Randomness from WorldRng
- Logs a debug line per species at init

### [SandboxObserve](../systems/SandboxObserve.md)

- On a RESET destroys and recreates every animal, ragdoll and agent
- Pushes trainer stats

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/train/worlds_env.cpp:198`](../../../src/train/worlds_env.cpp#L198) | **W** | sets `requested` on RESET |
| [`src/train/worlds_env.cpp:72`](../../../src/train/worlds_env.cpp#L72) | **R** | a world with it has agents |
| [`src/logic/sandbox/sandbox.cpp:750`](../../../src/logic/sandbox/sandbox.cpp#L750) | **RW** | created / consumed by the sandbox |
| [`src/logic/agents/pursuit.cpp:160`](../../../src/logic/agents/pursuit.cpp#L160) | **RW** | created / consumed by pursuit |

