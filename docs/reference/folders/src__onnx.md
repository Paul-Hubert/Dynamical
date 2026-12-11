---
title: "src/onnx"
kind: folder
generated: tools/gen_reference.py
---
# `src/onnx/`

ONNX Runtime inference of the policies the ML-Agents trainer exports (docs/physical-agents/inference-and-replay.md), and the systems that answer agents with them outside training: `Policy` (one agent per world), `Policies` (component agents by behaviour) and the viewer's `ModelWatcher` (hot-loads checkpoints). Built as the `dynamical_onnx` library (defines `DYNAMICAL_ONNX`) when ONNX Runtime is available.

## How it fits together

Two model wrappers: `PolicyRunner` (policy_runner.h) for the classic export, one `obs_0 [batch, n]` input and continuous actions (deterministic = the mean, else mean + noise, both already clamped like the trainer's), validated at load and refusing recurrent models; and `AgentPolicy` (agent_policy.h) for any layout: `obs_0..k` (vector, then each sensor; buffers as [rows, size]), `action_masks` (all ones), continuous and discrete outputs, checked against the agent at its first run. Both throw `PolicyError`; `run` is thread-safe so worlds stepping in parallel can share a session. `AgentPolicy` sessions are shared process-wide by canonical path + modification time.

`makePolicyHandle` picks the wrapper from an `AgentIO`'s layout and fills a `PolicyHandle`, the world context variable `Policy@act` runs. `ModelWatcher` (host) resolves specs (`file.onnx`, `latest:<dir>` with an optional `*` component and `|fallback`) to files, injects handles into the worlds and records `PolicySources` for the viewer panels; `Policies@act` resolves a model per behaviour from a run folder (`findBehaviorModel`: `<behavior>.onnx`, else the largest step under `<behavior>/`) or an explicit map.

Entry point: `registerPolicySystems()` (registers `Policies`, `Policy`, `ModelWatcher`), called by `dynamical` and by `dynamical_train` (for `mode=eval`). The training host's eval modes build handles directly (`src/train/train_host.cpp`, `animal_host.cpp`).

## Files

| File | Role |
|---|---|
| [`agent_policy.cpp`](../../../src/onnx/agent_policy.cpp) | `AgentPolicy` load and run, the process-wide session cache, `findBehaviorModel`, `Policies` tick and registration, `makePolicyHandle` |
| [`agent_policy.h`](../../../src/onnx/agent_policy.h) | `AgentPolicy` (any layout), `findBehaviorModel`, the `Policies` system (`AgentPoliciesSys`) |
| [`policy_runner.cpp`](../../../src/onnx/policy_runner.cpp) | ONNX Runtime session for `PolicyRunner`: input / output validation, constant outputs (version, memory size, action shape), batched run |
| [`policy_runner.h`](../../../src/onnx/policy_runner.h) | `PolicyRunner` (single-vector model), `PolicyError`, the `PolicyHandle` world context variable, `makePolicyHandle` |
| [`policy_systems.cpp`](../../../src/onnx/policy_systems.cpp) | `Policy` tick; `ModelWatcher` spec parsing, `latest` directory search with glob, feeds, stable-file polling and loading |
| [`policy_systems.h`](../../../src/onnx/policy_systems.h) | Systems `Policy` and `ModelWatcher`, host context `PolicySources` / `PolicySource`, `registerPolicySystems` |

## Systems implemented here

- [ModelWatcher](../systems/ModelWatcher.md): Viewer host system: loads ONNX policies for the worlds (a file, or the newest checkpoint of a training run, watched for new ones) and injects them as each world's `PolicyHandle`.
- [Policies](../systems/Policies.md): Act phase for worlds whose agents are AgentIO components: every agent that asked for a decision gets its behaviour's ONNX policy's action, as the training host would give it the trainer's.
- [Policy](../systems/Policy.md): Act phase: runs the world's `PolicyHandle` on its single `AgentIO` observation to write the window's action.

## Components and context types defined here

- [`PolicyHandle`](../components/PolicyHandle.md) (context): World context variable: the policy the world's Policy system runs on its AgentIO.
- [`PolicySources`](../components/PolicySources.md) (context): Host context variable: what policy each world runs, written by ModelWatcher.

