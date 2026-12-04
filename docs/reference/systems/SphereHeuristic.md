# SphereHeuristic

`SphereHeuristicSys` · [`src/logic/agents/sphere_roller.cpp`](../../../src/logic/agents/sphere_roller.cpp) · scope World · renderer no · folder [src/logic/agents](../folders/src/logic/agents/README.md)

A proportional controller as the sphere roller's action source, for comparison with a trained policy.

## Behaviour

Only `tick`, as `SphereHeuristic@act` (it replaces `TrainerActions@act`). If the world has an `AgentIO` context variable whose observation has 16 floats, `action = sphereHeuristic(observation)`: torque = up × (target − velocity) in the goal frame (velocity x, z from the observation, target (0, 0, target speed)), gain 1, each component clamped to [-1, 1]. Rolling without slipping, a torque along up × Δv accelerates the sphere along Δv.

## Parameters

None.

## Components

None.

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [AgentIO](../components/AgentIO.md) | readwrite | tick | `find`; observation read, action written |

## Side effects

None.

## Order and dependencies

In the Act slot, before `SphereControl` (which reads the action at the window start). It reads the observation `SphereObserve` wrote at the end of the last window. Scenes: sphere_view_heuristic.

## Tests

[tests/unit/sphere_roller.cpp](../../../tests/unit/sphere_roller.cpp) SR.3 (the heuristic's torque), SR.6, SR.11 (it tracks the target, zero torque does not).
