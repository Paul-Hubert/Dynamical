# ModelWatcher

`ModelWatcherSys` · [`src/onnx/policy_systems.cpp`](../../../src/onnx/policy_systems.cpp) · scope Host · renderer no · folder [src/onnx](../folders/src/onnx/README.md)

The viewer's model loader. It loads ONNX policies for the scene's worlds and injects them into each world's registry as a [PolicyHandle](../components/PolicyHandle.md), which the world's [Policy](Policy.md) system runs. A spec can follow a training run: it picks up each newer checkpoint as the trainer writes it, so a policy can be watched while it learns ([docs/physical-agents/inference-and-replay.md](../../physical-agents/inference-and-replay.md)).

## Behaviour

**Constructor.** Reads the params and emplaces [PolicySources](../components/PolicySources.md) in the host registry.

**First tick** (not init: the host systems init before the worlds configure their agents). It reads the [Worlds](../components/Worlds.md) host context variable (none means no worlds) and sizes `PolicySources` to one entry per world.

Each world's spec is its `models` override or `model`. Worlds with the same spec share one feed, and one session. For each feed:
- **A plain file**: loaded at once. The step is parsed from `<name>-<step>.onnx`, or -1.
- **`latest:<dir>`**: the `<behavior>-<step>.onnx` with the largest step in `dir`.
  - One path component may hold `*` (`latest:runs/*/WheelRoller`). Every matching directory is searched, and the newest checkpoint of the directory whose newest checkpoint was written last wins.
  - `latest:<dir>|<file.onnx>` loads the fallback file while no checkpoint exists.
  - With neither, the worlds get the error "no `<behavior>-<step>.onnx` in dir" and a warning is logged.

**Loading** a file for a feed:
1. Takes the [AgentIO](../components/AgentIO.md) context variable of the feed's first world. A world without an agent (or with observation size 0) is an error.
2. `makePolicyHandle` chooses a `PolicyRunner` when the agent has no sensors and no discrete branches, and an `AgentPolicy` otherwise. Either one checks the model against the layout and throws `PolicyError` when it does not fit.
3. On success, `insert_or_assign` puts the handle in every world of the feed, the world's `PolicySource` gets the file and step and its error is cleared, and an info line is logged.
4. On failure, the worlds' `PolicySource::error` says why, and the previous handle (if any) stays.

**Later ticks.** It only polls when some feed is a `latest:` spec and the run is not deterministic ([RunArgs](../components/RunArgs.md)`::deterministic()`, a fixed frame clock: captures and probes never change model mid-run). It polls every `poll` seconds of wall clock. For each `latest:` feed, a checkpoint that is not the loaded one becomes a candidate. It is loaded only when the next poll sees the same file with the same size and modification time, since the trainer may still be writing it.

## Parameters

| Param | Default | Meaning |
|---|---|---|
| `model` | `""` | Spec for every world: `<file.onnx>`, `latest:<dir>`, `latest:<dir>\|<fallback.onnx>`. Empty: no policy |
| `models` | `{}` | `{ "<world index>": <spec> }` overrides |
| `poll` | `2.0` | Seconds of wall clock between directory scans |
| `deterministic` | `true` | The mean action (false: mean + noise, as in training) |

## Components

None.

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [PolicySources](../components/PolicySources.md) | create, write | constructor, tick | Host registry: what each world runs, for panels |
| [Worlds](../components/Worlds.md) | read | tick | Host registry: the worlds |
| [RunArgs](../components/RunArgs.md) | read | tick | Host registry: no polling in deterministic runs |
| [AgentIO](../components/AgentIO.md) | read | tick | Each world's registry: the agent's layout |
| [PolicyHandle](../components/PolicyHandle.md) | create, write | tick | Each world's registry: the loaded policy |

## Side effects

- Reads directories and `.onnx` files on disk. Opens ONNX Runtime sessions (`PolicyRunner`: one per load; `AgentPolicy`: through the process-wide cache keyed by path and modification time).
- Writes context variables of other registries (the worlds') from the host. In `dynamical` the worlds are stepped by `WorldStepper` on the same thread between frames.
- Logs: info on each load, a warning for an empty `latest:` directory, an error for a refused model.

## Order and dependencies

A host `pre` system, listed before `WorldStepper` in the view scenes so a new handle is in place before the worlds step. It needs `Worlds` (created by `Game` before host init) and worlds whose agent is the `AgentIO` context variable: it does not serve component agents, which is what [Policies](Policies.md) is for. Scenes include `walker_view`, `walker_terrain_view`, `animal_view`, `animal_terrain_view`, `devita_view`, `player_deer`, `sphere_view`, `sphere_view_heuristic`, `vr_roller` and `wheel_view`.

## Tests

`SR.15` in [tests/onnx/policy_runner.cpp](../../../tests/onnx/policy_runner.cpp): `latest` picks the largest step, and across runs the most recent run. `SR.18` in [tests/onnx/vr_roller.cpp](../../../tests/onnx/vr_roller.cpp) uses the `models` override.
