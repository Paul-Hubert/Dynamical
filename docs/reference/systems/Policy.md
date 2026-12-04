# Policy

`PolicySys` · [`src/onnx/policy_systems.cpp`](../../../src/onnx/policy_systems.cpp) · scope World · renderer no · folder [src/onnx](../folders/src/onnx/README.md)

Runs a trained policy in a world whose one agent is the [AgentIO](../components/AgentIO.md) context variable (the sphere roller, the human walker, a single physical animal). Scenes put it where a training template has `TrainerActions@act`: `"systems": { "replace": { "TrainerActions@act": "Policy@act" } }`. It reads its policy from the world's [PolicyHandle](../components/PolicyHandle.md), which something else injects: [ModelWatcher](ModelWatcher.md) in the viewer, `TrainHost` in `mode=eval`, or a test.

## Behaviour

`tick` (on the Act tick when declared `@act`):
1. Without a `PolicyHandle` or an `AgentIO` context variable, it does nothing. The action stays as it was (zeros at the start).
2. If the handle has an `AgentPolicy` (agents with sensors or discrete branches, such as a walker with its `nogail_order` sensor), it runs it on the agent: observation and sensors in, `action` and `discrete` out, deterministic as the handle says. A `PolicyError` (a layout that does not match) is logged, and the handle's `agent` is reset, so that policy is not run again until a new handle arrives.
3. Otherwise, if it has a `PolicyRunner`, it runs it on the observation (batch 1) only when the agent's observation and action sizes match the runner's. If they do not match, it silently skips.

It reads the observation the Observe phase wrote at the end of the previous window, so the action it writes is used for the coming window.

## Parameters

None.

## Components

None.

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [PolicyHandle](../components/PolicyHandle.md) | readwrite | tick | The policy; its `agent` is dropped on a layout error |
| [AgentIO](../components/AgentIO.md) | readwrite | tick | Observation and sensors read; action and discrete written |

## Side effects

- One ONNX Runtime `Session::Run` on the CPU per decision window. The session is shared with the other worlds that got the same handle, and `Run` is safe from several threads.
- An error log line when an `AgentPolicy` refuses the agent.

## Order and dependencies

Phase `@act`, before the systems that turn the action into drives (`DriveTargets`, `AnimalDrive@act`, `SphereControl`, and so on), in the place of `TrainerActions`. A handle swapped by `ModelWatcher` between ticks takes effect at the next act tick. Scenes include `walker_eval`, `walker_view`, `walker_terrain_*`, `animal_eval`, `animal_view`, `animal_orders_eval`, `animal_terrain_*`, `devita_view`, `player_deer`, `sphere_view`, `vr_roller` and `wheel_view`.

## Tests

`SR.16` in [tests/onnx/policy_runner.cpp](../../../tests/onnx/policy_runner.cpp) (the Policy system writes the policy's action, and the trained policy beats the controller), and `SR.18` to `SR.20` in [tests/onnx/vr_roller.cpp](../../../tests/onnx/vr_roller.cpp).
