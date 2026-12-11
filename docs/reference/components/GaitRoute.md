---
title: "GaitRoute"
kind: component
generated: tools/gen_reference.py
header: "src/logic/agents/walk_routes.h:66"
registered_as: ""
---
# GaitRoute

The route the kinematic walker is recording (GaitRoutes): episode count, the drawn start and direction, and the recording window.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/agents/walk_routes.h:66`](../../../src/logic/agents/walk_routes.h#L66) |

## Description

On the rig entity.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `episode` | `int` | 0 | routes started so far |
| `found` | `bool` | false | drawn in the slope band |
| `from` | `glm::vec3` | 0 | start point on the ground |
| `direction` | `glm::vec3` | (0, 0, -1) | horizontal |
| `start_tick` | `uint64_t` | 0 | WorldClock tick of the route's start |
| `warm_ticks` | `uint64_t` | 0 | recorded from start_tick + warm_ticks |

## Lifecycle

get_or_emplace by GaitRoutes; updated at each route start.

## Systems that touch it

| | Systems |
|---|---|
| **RW** readwrite | [GaitRoutes](../systems/GaitRoutes.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [GaitRoutes](../systems/GaitRoutes.md) | system | World | **RW** | get_or_emplace | episode, found, from, direction, start_tick, warm_ticks |

## Side effects of those systems

### [GaitRoutes](../systems/GaitRoutes.md)

- Destroys and (through GaitFootIK next tick) recreates the leg IK entities at each route.
- Draws from WorldRng.
- Logs a warning when no route is found.

