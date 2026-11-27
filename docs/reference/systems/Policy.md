# Policy

| | |
|---|---|
| Class | `dy::PolicySys` (`src/onnx/policy_systems.h`, `src/onnx/policy_systems.cpp`) |
| Registered | `src/onnx/policy_systems.cpp` (`registerPolicySystems`, only in mains linking `dynamical_onnx`) — scope World, needs renderer no |
| Params | none |
| Runs | world fixed lane as `Policy@act`, in the slot of `TrainerActions@act` of a training template (the eval and view scenes replace it), before the systems that apply the action |

## Purpose

Inference for a world with one agent (the `AgentIO` context variable): the world's `PolicyHandle` turns the observation
of the last window into the action of the coming one. Without a handle nothing happens and the action stays as it is
(zeros, or what something else wrote).

## Behaviour

**tick**:

1. Returns when the world's context has no `PolicyHandle` or no `AgentIO`.
2. With `handle.agent` (an `AgentPolicy`, for agents with sensors or discrete branches): `run(io, deterministic)` fills
   `io.action` and `io.discrete` from `io.observation` and the sensors. A `PolicyError` (layout mismatch, ONNX Runtime
   error) is logged and `handle.agent` reset, so it is not run again until a new handle is injected.
3. Otherwise with `handle.runner` (a `PolicyRunner`: one vector observation, continuous actions): when
   `io.observation.size()` and `io.action.size()` equal the model's sizes, `runner->run(observation, 1, action,
   deterministic)`; a size mismatch is skipped silently.

The handle is read every Act tick: replacing it (`ModelWatcher`) swaps the policy at the next decision.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `PolicyHandle` | context | RW | find; `agent` reset after an error |
| `AgentIO` | context | RW | find; observation and sensors read, action and discrete written |

## Side effects

- ONNX Runtime inference on the world's thread; an error log when an agent policy fails.

## Interactions

- `ModelWatcher` (viewer host), tests and hosts (`makePolicyHandle`) put the `PolicyHandle` in the world.
- The agent's `@observe` system wrote the observation at the end of the last window; its control systems read
  `io.action` after this one.

## Tests and scenes

`SR.16` (`tests/onnx/policy_runner.cpp`: the Policy system writes the policy's action, and the trained policy beats the
controller on marching cubes), `SR.18` to `SR.20` (`tests/onnx/vr_roller.cpp`).
