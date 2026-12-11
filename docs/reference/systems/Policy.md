---
title: "Policy"
kind: system
generated: tools/gen_reference.py
class: "PolicySys"
scope: "World"
---
# Policy
Act phase: runs the world's `PolicyHandle` on its single `AgentIO` observation to write the window's action.
| | |
|---|---|
| Kind | system |
| Class | `PolicySys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/onnx/policy_systems.h:22`](../../../src/onnx/policy_systems.h#L22), [`src/onnx/policy_systems.cpp:20`](../../../src/onnx/policy_systems.cpp#L20) |

## Functionality

Does nothing without both a `PolicyHandle` and an `AgentIO` context variable in the world (the action then stays as it is). With `handle.agent` (an `AgentPolicy`, for agents with sensors or discrete branches such as walkers with their order sensor) it runs it on the AgentIO (observation and sensors in, action and discrete out); on a `PolicyError` it logs and drops the agent policy. Otherwise with `handle.runner` (a `PolicyRunner`, one vector in, continuous actions out) it runs it when the AgentIO's observation and action sizes match the model's, silently skipping otherwise. `handle.deterministic` picks the mean or the sampled action.

The handle is injected by `ModelWatcher` (viewer), by the training host's eval modes (`train_host.cpp:266`, `animal_host.cpp:109`) or by tests; replacing it swaps the policy at the next decision.

Listed as `Policy@act` (replacing `TrainerActions@act`) in `sphere_view`, `vr_roller`, `wheel_view`, `walker_view`, `walker_eval`, `walker_terrain_view`, `walker_terrain_eval`, `devita_view`, `animal_view`, `animal_eval`, `animal_terrain_view`, `animal_terrain_eval`, `animal_orders_eval`, `player_deer`.

## Lifecycle

### `tick`

One inference per window on the world's agent.

## Expected behaviour

- A layout mismatch with a `PolicyRunner` leaves the action unchanged; with an `AgentPolicy` it logs an error and the handle's agent policy is dropped.
- Does not consult or clear `AgentIO::requested` (the world agent asks every window).

## Ordering

Act phase (first tick of a window), before the systems that read the action.

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`PolicyHandle`](../components/PolicyHandle.md) | **RW** (readwrite) | find | runner / agent policy; `agent` reset on error |
| [`AgentIO`](../components/AgentIO.md) | **RW** (readwrite) | find | observation and sensors in, action and discrete out |

## Side effects

- ONNX Runtime inference on the CPU
- Logs an error when the agent policy does not fit

## Tests

- SR.13-SR.16 tests/onnx/policy_runner.cpp
- SR.18-SR.20 tests/onnx/vr_roller.cpp
- AP.* tests/onnx/agent_policy.cpp

## See also

- [docs/physical-agents/inference-and-replay.md](../../../docs/physical-agents/inference-and-replay.md)

