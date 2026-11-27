# src/onnx

Inference of exported ML-Agents policies with ONNX Runtime on the CPU (library `dynamical_onnx`, built with
`DYNAMICAL_ONNX`): the single-agent runner, the any-layout agent policy, and the systems that run them in worlds or load
them in the viewer.

## Files

| File | What |
|---|---|
| `policy_runner.h`, `policy_runner.cpp` | `PolicyRunner` (one `obs_0` input, continuous outputs, layout validated at load, recurrent models refused), `PolicyError`, `PolicyHandle` (world context), `makePolicyHandle` declaration |
| `agent_policy.h`, `agent_policy.cpp` | `AgentPolicy` (inputs `obs_<i>` and `action_masks`, continuous and discrete outputs, sizes learnt from one run on zeros, checked against the agent at each run), a process-wide session cache per file, `findBehaviorModel`, `AgentPoliciesSys`, `registerAgentPolicies`, `makePolicyHandle` |
| `policy_systems.h`, `policy_systems.cpp` | `PolicySys` (world), `PolicySource`, `PolicySources` (host context), `ModelWatcherSys` (host, `latest:` specs with glob and polling), `registerPolicySystems` |

## Main types and entry points

- `PolicyHandle` in a world's context is what `Policy@act` runs; `makePolicyHandle(onnx, io)` picks `PolicyRunner` or
  `AgentPolicy` from the agent's layout.
- `Policies@act` runs a policy per behaviour for worlds whose agents are `AgentIO` components.
- `registerPolicySystems()` is called by `main.cpp`, `train_main.cpp` (mode=eval) and the tests when ONNX is linked.

## Systems defined here

[Policies](../systems/Policies.md), [Policy](../systems/Policy.md), [ModelWatcher](../systems/ModelWatcher.md).

Tests: `SR.13` to `SR.16` (`tests/onnx/policy_runner.cpp`), `SR.18` to `SR.20` (`tests/onnx/vr_roller.cpp`), `AP.1` to
`AP.3` (`tests/onnx/agent_policy.cpp`).
