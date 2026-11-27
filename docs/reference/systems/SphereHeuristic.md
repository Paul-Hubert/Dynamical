# SphereHeuristic

| | |
|---|---|
| Class | `dy::SphereHeuristicSys` (`src/logic/agents/sphere_roller.h`, `src/logic/agents/sphere_roller.cpp`) |
| Registered | `src/logic/agents/sphere_roller.cpp` — scope World, needs renderer no |
| Params | none |
| Runs | world fixed lane, `@act`, in place of `TrainerActions` (scene `sphere_view_heuristic`) |

## Purpose

A proportional controller for the sphere roller, to compare with a policy.

## Behaviour

When the world has an `AgentIO` whose observation has 16 floats: `action = sphereHeuristic(observation)`: with the velocity
(x, z) and the target (0, 0, target speed) in the goal frame, torque = up x (target - velocity) (rolling without slipping
accelerates the sphere along the torque's up-cross), each component clamped to [-1, 1].

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `AgentIO` | context | RW | find; observation read, action written |

## Side effects

None.

## Interactions

Reads the observation `SphereObserve` wrote at the end of the last window; `SphereControl` turns the action into a torque.

## Tests and scenes

`tests/unit/sphere_roller.cpp` (SR.3, SR.6, SR.11, SR.23 use `sphereHeuristic`), `tests/onnx/vr_roller.cpp` (SR.19 policy beats it).
