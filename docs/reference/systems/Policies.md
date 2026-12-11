---
title: "Policies"
kind: system
generated: tools/gen_reference.py
class: "AgentPoliciesSys"
scope: "World"
---
# Policies
Act phase for worlds whose agents are AgentIO components: every agent that asked for a decision gets its behaviour's ONNX policy's action, as the training host would give it the trainer's.
| | |
|---|---|
| Kind | system |
| Class | `AgentPoliciesSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/onnx/agent_policy.h:61`](../../../src/onnx/agent_policy.h#L61), [`src/onnx/agent_policy.cpp:212`](../../../src/onnx/agent_policy.cpp#L212), [`src/onnx/agent_policy.cpp:244`](../../../src/onnx/agent_policy.cpp#L244) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `models` | string | "" | A trainer run folder: `<dir>/<behavior>.onnx`, else the largest-step `<dir>/<behavior>/<behavior>-<step>.onnx` (`findBehaviorModel`). |
| `behaviors` | object | {} | `{ "<behavior>": "<file.onnx>" }`, looked up before `models`. An empty string means no model. |
| `prefix` | string | "" | Only behaviours whose name starts with it get a policy (e.g. `Animal_`: the walkers, leaving the minds to the scripted ones). |
| `deterministic` | bool | true | Mean action (true) or sampled (false). |

## Functionality

For every entity with an `AgentIO` component: a `done` agent has `requested` cleared and is skipped (it gets no action, as with the trainer). An agent that asked (`requested`) gets the policy of its behaviour (`policyOf`, agent_policy.cpp:221): looked up once per behaviour and cached (null when none): skipped when `prefix` does not match; the file from `behaviors`, else `findBehaviorModel(models, behavior)`; loaded through a process-wide cache of `AgentPolicy` sessions keyed by canonical path and modification time (shared by all worlds, weak pointers), with an info log of its layout or an error log when it fails; a debug log when nothing is found.

`AgentPolicy::run` feeds `obs_0` (the vector), `obs_1..` (the sensors in order, buffers as [rows, size]) and `action_masks` (all ones) and copies the continuous and discrete outputs (`deterministic_` or sampled) into `action` / `discrete`, discrete choices clamped to their branch. On success `requested` is cleared and the stats dropped (the host would consume them). On a layout mismatch (`PolicyError`) it logs and forgets the behaviour's policy (cached as null from then on). Behaviours without a model are left for another system (the sandbox's scripted minds) or nobody.

Listed as `Policies@act` (replacing `TrainerActions@act`) in `pursuit_eval`, `sandbox_eval`, `sandbox_view`. Does not touch the world's `AgentIO` context variable (that is `Policy`).

## Lifecycle

### `tick`

Inference for every component agent that asked.

## Expected behaviour

- An answered agent has `requested == false` and empty stats; an unanswered one keeps `requested`.
- A done agent never gets an action and its request is cleared.
- A model that does not fit its agents is used at most once, then ignored for the rest of the run.

## Ordering

Act phase, before the systems that read the actions (`Pursuit`, `Sandbox`). In the sandbox, before `Sandbox`'s `heuristic` pass, which answers what is still `requested`.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`AgentIO`](../components/AgentIO.md) | **RW** (readwrite) | view | observation and sensors in; action, discrete out; requested and stats cleared |

## Context variables (read / write)

_None._

## Side effects

- Reads ONNX files and directory listings
- Creates ONNX Runtime sessions in a process-wide cache (global state)
- Logs loads and errors

## Tests

- AP.* tests/onnx/agent_policy.cpp

## See also

- [docs/action-agents.md](../../../docs/action-agents.md)

