---
title: "SphereHeuristic"
kind: system
generated: tools/gen_reference.py
class: "SphereHeuristicSys"
scope: "World"
---
# SphereHeuristic
Act phase: replaces the sphere roller's action with the proportional controller `sphereHeuristic` on the last observation.
| | |
|---|---|
| Kind | system |
| Class | `SphereHeuristicSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/agents/sphere_roller.h:141`](../../../src/logic/agents/sphere_roller.h#L141), [`src/logic/agents/sphere_roller.cpp:334`](../../../src/logic/agents/sphere_roller.cpp#L334) |

## Functionality

When the world's `AgentIO` exists and its observation has the sphere's 16 floats, sets `action = sphereHeuristic(observation)`: the torque `up x (target - velocity)` in the goal frame (target = (0, 0, target speed), velocity's y ignored), gain 1, each component clamped to [-1, 1]. Rolling without slipping, a torque along `up x dv` accelerates the sphere along `dv`. A baseline to compare policies against.

Used as `SphereHeuristic@act` in `sphere_view_heuristic.scene.json` (replacing `TrainerActions@act`).

## Lifecycle

### `tick`

Writes the action from the observation.

## Expected behaviour

- Does nothing for an agent whose observation is not 16 floats.

## Ordering

Act phase, before `SphereControl` reads the action.

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`AgentIO`](../components/AgentIO.md) | **RW** (readwrite) | find | reads observation, writes action |

## Side effects

_None._

## Tests

- SR.* tests/unit/sphere_roller.cpp

## See also

- [docs/physical-agents/sphere-roller.md](../../../docs/physical-agents/sphere-roller.md)

