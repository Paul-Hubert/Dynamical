# src/onnx

Policy inference: ML-Agents policies exported by the trainer as ONNX run on the CPU with ONNX Runtime ([docs/physical-agents/inference-and-replay.md](../../../../physical-agents/inference-and-replay.md), and the inference part of [docs/action-agents.md](../../../../action-agents.md)). Built as `dynamical_onnx` when `DYNAMICAL_ONNX` is on. It defines `DYNAMICAL_ONNX` for its users and is linked by `dynamical`, `dynamical_train` (for `mode=eval`) and the tests. `registerPolicySystems()` (which also calls `registerAgentPolicies()`) is called by those mains.

## Files

| File | Content |
|---|---|
| [`policy_runner.h`](../../../../../src/onnx/policy_runner.h) / [`.cpp`](../../../../../src/onnx/policy_runner.cpp) | `PolicyRunner`: one `obs_0 [batch, n]` input, continuous actions out. Validated at load against the expected sizes and the fork's constant outputs (`version_number`, `memory_size`, `continuous_action_output_shape`). Recurrent models are refused. `PolicyError`. The `PolicyHandle` context variable and `makePolicyHandle` (a `PolicyRunner` for a plain vector agent, an `AgentPolicy` otherwise) |
| [`agent_policy.h`](../../../../../src/onnx/agent_policy.h) / [`.cpp`](../../../../../src/onnx/agent_policy.cpp) | `AgentPolicy`: any exported layout (`obs_0..n`, buffer sensors, `action_masks`, continuous and discrete outputs), checked against an `AgentIO` at each run. A process-wide session cache keyed by path and modification time. `findBehaviorModel`. The `Policies` system |
| [`policy_systems.h`](../../../../../src/onnx/policy_systems.h) / [`.cpp`](../../../../../src/onnx/policy_systems.cpp) | The `Policy` and `ModelWatcher` systems, the `PolicySources` / `PolicySource` host context variable, `registerPolicySystems()` |

## Systems

| System | Scope | For |
|---|---|---|
| [Policy](../../../systems/Policy.md) | World (`@act`) | Worlds whose one agent is the `AgentIO` context variable: runs the world's `PolicyHandle` |
| [Policies](../../../systems/Policies.md) | World (`@act`) | Worlds whose agents are `AgentIO` components: each behaviour's model from a run folder |
| [ModelWatcher](../../../systems/ModelWatcher.md) | Host | The viewer: loads a file or follows a run's newest checkpoint, injects `PolicyHandle` into the worlds |

## Components and context variables

| Name | Kind | Where |
|---|---|---|
| [PolicyHandle](../../../components/PolicyHandle.md) | context | a world: `runner` or `agent`, `deterministic` |
| [PolicySources](../../../components/PolicySources.md) | context | the host: what each world runs (spec, file, step, error) |

## Notes

- Inputs are raw observations. The normaliser is in the exported graph. The deterministic output is the mean, already clamped as the trainer sends it.
- `Session::Run` is safe from several threads: worlds stepped in parallel share sessions.
- Sessions use 1 intra-op thread, 1 inter-op thread, and all graph optimisations. ONNX Runtime has one `Ort::Env` per translation unit (`dynamical` and `dynamical-agents`).
- Who injects `PolicyHandle`: `ModelWatcher`, `TrainHost::eval` / `evalAnimals` in [src/train](../train/README.md), `src/view/sphere_view.cpp`, and the tests.

## Tests

- [tests/onnx/policy_runner.cpp](../../../../../tests/onnx/policy_runner.cpp): `SR.13` to `SR.16`
- [tests/onnx/agent_policy.cpp](../../../../../tests/onnx/agent_policy.cpp): `AP.1` to `AP.3`
- [tests/onnx/vr_roller.cpp](../../../../../tests/onnx/vr_roller.cpp): `SR.18` to `SR.20`
