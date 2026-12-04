# Policies

`AgentPoliciesSys` · [`src/onnx/agent_policy.cpp`](../../../src/onnx/agent_policy.cpp) · scope World · renderer no · folder [src/onnx](../folders/src/onnx/README.md)

Inference for worlds whose agents are components: [AgentIO](../components/AgentIO.md) components of any behaviour that ask for decisions at their own rate, such as the sandbox's walkers and minds or the pursuit's chasers and runners. Every agent that asked gets its behaviour's policy's action, the way `WorldsEnvironment` would give it the trainer's ([docs/action-agents.md](../../action-agents.md), inference). A behaviour without a model is left alone, so another system (the sandbox's scripted minds) or nobody answers it.

## Behaviour

`tick`, over every entity with an `AgentIO`:
1. A `done` agent has its `requested` cleared and is skipped. It gets no action, as with the trainer.
2. An agent that did not ask is skipped. It keeps its last action.
3. It finds the policy of the agent's behaviour, looking it up once per behaviour; a miss is remembered as null.
   - Behaviours that do not start with `prefix` (when one is given) get none.
   - The file is `behaviors[<behavior>]` when listed. Otherwise `findBehaviorModel(models, behavior)` looks for `<models>/<behavior>.onnx` (what the trainer exports at the end of a run), else the largest step of `<models>/<behavior>/<behavior>-<step>.onnx`.
   - Sessions come from a process-wide cache keyed by canonical path and modification time, so every world and thread shares one `AgentPolicy` per file.
4. `AgentPolicy::run` feeds the inputs and writes the outputs:
   - `obs_0` is the vector observation and `obs_1...` the sensors in order (a buffer is `[rows, size]`). `action_masks` is all ones when the model has discrete actions.
   - It writes `(deterministic_)continuous_actions` into `action` and `(deterministic_)discrete_actions` into `discrete`, clamped to each branch.
   - A layout that does not fit throws `PolicyError`. The error is logged and the behaviour's policy is set to null, so it is not tried again.
5. When answered, `requested` and `stats` are cleared, as the training host does when it sends an agent.

It does not touch the [AgentIO](../components/AgentIO.md) context variable of single-agent worlds: that is [Policy](Policy.md)'s job.

## Parameters

| Param | Default | Meaning |
|---|---|---|
| `models` | `""` | A folder: a run of the trainer (`results/<run>`) |
| `behaviors` | `{}` | `{ "<behavior>": "<file.onnx>" }`, looked at before the folder |
| `prefix` | `""` | Only behaviours whose name starts with it (`Animal_`: the walkers only, the scripted minds over them) |
| `deterministic` | `true` | The mean action, or a sample |

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [AgentIO](../components/AgentIO.md) | readwrite | tick | Observation and sensors read; action and discrete written; `requested` and `stats` cleared |

## Context variables

None.

## Side effects

- Reads `.onnx` files and directories under `models`. Opens ONNX Runtime CPU sessions (intra-op threads 1, all graph optimisations) through a static cache shared by the process. Each new model is run once on zeros to read its action sizes.
- Logs: info when a behaviour gets a model (with its layout), debug when none is found, error when a model fails.
- Deterministic by default. With `deterministic=false` the model's own noise node samples.

## Order and dependencies

Phase `@act`, in the place of `TrainerActions@act` (`"replace": { "TrainerActions@act": { "name": "Policies@act", "params": {...} } }`), before the systems that read the actions ([Sandbox](Sandbox.md), `Pursuit`). In the sandbox it runs before `Sandbox`, whose `heuristic` param answers the minds it left. The agents must have asked in the previous Observe phase. Scenes: `sandbox_eval`, `sandbox_view`, `pursuit_eval`.

## Tests

In [tests/onnx/agent_policy.cpp](../../../tests/onnx/agent_policy.cpp):
- `AP.1`: a model with a vector and a buffer observation, continuous actions and a discrete branch
- `AP.2`: `findBehaviorModel`
- `AP.3`: Policies in pursuit worlds
