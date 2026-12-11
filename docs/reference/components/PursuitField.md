---
title: "PursuitField"
kind: context
generated: tools/gen_reference.py
header: "src/logic/agents/pursuit.h:68"
registered_as: ""
---
# PursuitField

World context variable of the pursuit: its parameters and counters.

| | |
|---|---|
| Kind | context |
| Header | [`src/logic/agents/pursuit.h:68`](../../../src/logic/agents/pursuit.h#L68) |

## Description

Holds the `PursuitParams` (pursuit.h:25) the `Pursuit` system parsed (field, chasers, runners, catch_radius, speed, sprint, turn_rate, stamina_drain, stamina_gain, chaser_decisions, runner_decisions, runner_every, alive_reward, others, runners_still, approach_reward; see the system's params for units and defaults) and world counters.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `params` | `PursuitParams` | (defaults of PursuitParams) | the scene's parameters |
| `windows` | `uint64_t` | 0 | decision windows observed (PursuitObserve) |
| `catches` | `uint64_t` | 0 | runners caught since the world began |
| `births` | `uint64_t` | 0 | runners born to replace ended ones |

## Lifecycle

Emplaced by `Pursuit` in preinit; lives as long as the world.

## Systems that touch it

| | Systems |
|---|---|
| **RW** readwrite | [Pursuit](../systems/Pursuit.md), [PursuitObserve](../systems/PursuitObserve.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Pursuit](../systems/Pursuit.md) | system | World | **RW** | emplace, get | params, `births` and `catches` counters |
| [PursuitObserve](../systems/PursuitObserve.md) | system | World | **RW** | get | params, `windows` counter |

## Side effects of those systems

### [Pursuit](../systems/Pursuit.md)

- Creates and destroys entities (dots)
- Randomness from the world's `WorldRng`

### [PursuitObserve](../systems/PursuitObserve.md)

- On a RESET destroys every dot and creates new ones
- Pushes trainer stats on the agents

