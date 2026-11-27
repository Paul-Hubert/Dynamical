# Policies

| | |
|---|---|
| Class | `dy::AgentPoliciesSys` (`src/onnx/agent_policy.h`, `src/onnx/agent_policy.cpp`), inference by `dy::AgentPolicy` |
| Registered | `src/onnx/agent_policy.cpp` (`registerAgentPolicies`, called by `registerPolicySystems`, only in mains linking `dynamical_onnx`) — scope World, needs renderer no |
| Params | `models` (string, ""): a trainer run folder; `behaviors` (object `{ "<behavior>": "<file.onnx>" }`, {}): explicit files, looked at before the folder; `prefix` (string, ""): only behaviours whose name starts with it; `deterministic` (bool, true): deterministic outputs |
| Runs | world fixed lane as `Policies@act` (in place of `TrainerActions@act`: `pursuit_eval`, `sandbox_eval`, `sandbox_view`), after the `@observe` systems of the previous window posted the agents' requests |

## Purpose

Inference for worlds whose agents are `AgentIO` components (several agents and behaviours per world): every agent that
asked for a decision gets its behaviour's exported policy's action, the way the training host would give it the
trainer's. A behaviour without a model is left alone, for another system (a heuristic) or for nobody.

## Behaviour

**Constructor**: reads the params.

**tick**: for each entity with `AgentIO`:

1. `done` agents: `requested` is cleared and the agent skipped (an episode that ended asks for nothing).
2. Agents that did not ask (`requested` false) are skipped.
3. `policyOf(behavior)`, cached per behaviour (a null entry means "looked for, none"):
   - outside `prefix`: none;
   - the file of `behaviors[behavior]` (an empty string counts as no file), else `findBehaviorModel(models, behavior)`:
     `<models>/<behavior>.onnx` (what the trainer exports when a run ends) or the largest step of
     `<models>/<behavior>/<behavior>-<step>.onnx` (its checkpoints);
   - loaded through a process-wide cache of `std::weak_ptr<AgentPolicy>` by path (one ONNX Runtime session per file,
     shared across worlds and threads, mutex guarded). The constructor reads the model's inputs (`obs_<i>` with fixed
     sizes, `action_masks`; any other input is refused as a recurrent model) and outputs (continuous and / or discrete,
     deterministic and sampled), and runs it once on zeros to learn the action sizes. Logs `Policies: <behavior> from
     <file> (<layout>)`, or an error; no file logs at debug level when `models` or `behaviors` was given.
4. `AgentPolicy::run(io, deterministic)`: `obs_0` is `io.observation`, `obs_<i>` the i-th sensor's data, the masks are
   all ones (their total must equal the sum of `io.branches`); every size must match the model's, and the model's
   continuous size and branch count must match the agent's. The continuous outputs go to `io.action`, the discrete
   choices (int64, int32 or float tensors) to `io.discrete`, clamped to each branch.
5. On a `PolicyError` the error is logged and the behaviour's cache entry set to null: it is not tried again.
6. On success `requested` is cleared and `stats` emptied (the host would consume them).

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `AgentIO` | component | RW | view: behavior, observation, sensors, branches, done read; action, discrete, requested, stats written |

## Side effects

- Loads `.onnx` files (ONNX Runtime sessions, one intra-op thread each) on first use per behaviour; inference on the
  world's thread.
- Logs per behaviour (info, debug, error).

## Interactions

- `@observe` systems of the agents (`SandboxObserve`, the pursuit observers) set `requested`; the `@act` systems after
  it in the lane apply `io.action` / `io.discrete`.
- With no model for a behaviour, a heuristic system in the lane may answer the request instead.

## Tests and scenes

`AP.1`, `AP.2`, `AP.3` (`tests/onnx/agent_policy.cpp`; `AP.3` runs `Policies` in the pursuit worlds: trained chasers
catch standing runners, chasers without a model do not).
