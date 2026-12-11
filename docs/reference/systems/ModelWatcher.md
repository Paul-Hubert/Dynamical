---
title: "ModelWatcher"
kind: system
generated: tools/gen_reference.py
class: "ModelWatcherSys"
scope: "Host"
---
# ModelWatcher
Viewer host system: loads ONNX policies for the worlds (a file, or the newest checkpoint of a training run, watched for new ones) and injects them as each world's `PolicyHandle`.
| | |
|---|---|
| Kind | system |
| Class | `ModelWatcherSys` |
| Scope | Host |
| Needs renderer | no |
| Sources | [`src/onnx/policy_systems.h:52`](../../../src/onnx/policy_systems.h#L52), [`src/onnx/policy_systems.cpp:86`](../../../src/onnx/policy_systems.cpp#L86), [`src/onnx/policy_systems.cpp:131`](../../../src/onnx/policy_systems.cpp#L131), [`src/onnx/policy_systems.cpp:208`](../../../src/onnx/policy_systems.cpp#L208) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `model` | string | "" | Spec for every world: `<file.onnx>`, or `latest:<dir>` (newest `<behavior>-<step>.onnx` of dir, polled), optionally `latest:<dir>\|<fallback.onnx>`. One path component of dir may contain `*`. Empty: no policy. |
| `models` | object | {} | `{ "<world index>": <spec> }`: per-world overrides of `model`. |
| `poll` | float | 2.0 | Seconds (wall clock) between two polls of `latest:` directories. |
| `deterministic` | bool | true | Run the policies on their mean action (false: sampled, as in training). |

## Functionality

The constructor parses the params and emplaces the host's `PolicySources` context variable.

On its first tick (`first`, policy_systems.cpp:131; host systems init before the worlds configure their agents, hence not in init) it sizes `PolicySources::worlds` to the `Worlds` count, gives each world its spec (override or `model`), groups worlds with the same spec into one *feed*, and loads each feed: a plain file directly; a `latest:` spec from `latest(dir)` (the largest `<name>-<step>.onnx` of dir; with a `*` component, among the matching directories the one whose newest checkpoint was written last), or from its `|fallback` when there is none, or records the error `no <behavior>-<step>.onnx in <dir>` and logs a warning.

`load` (policy_systems.cpp:179) takes the layout from the first world of the feed: its `AgentIO` context variable must exist and have observations, else the error `world N has no agent`. It builds a `PolicyHandle` with `makePolicyHandle` (a `PolicyRunner` for a single vector and continuous actions, a shared `AgentPolicy` otherwise) and `insert_or_assign`s it into every world of the feed, recording file, step (from the file name) and clearing the error in `PolicySources`; a `PolicyError` is recorded as the error and logged.

Later ticks poll: nothing when no feed is `latest:`, nothing in fixed-clock runs (`RunArgs::deterministic()`), and at most every `poll` seconds of wall clock. A newer checkpoint is loaded once two consecutive polls see the same file with the same size and modification time (the trainer may still be writing it).

Used in `sphere_view`, `sphere_view_heuristic`, `vr_roller`, `wheel_view`, `walker_view`, `walker_terrain_view`, `devita_view`, `animal_view`, `animal_terrain_view`, `player_deer`. Registered only by the mains that link `dynamical_onnx` (`registerPolicySystems`).

## Lifecycle

### `tick`

First tick: build the feeds and load. Then poll `latest:` feeds every `poll` seconds and hot-swap stable new checkpoints.

## Expected behaviour

- Worlds sharing a spec share one ONNX session.
- A checkpoint is only loaded after two polls agree on its size and time.
- No polling in deterministic (fixed-clock) runs: the policy is the one found at the start.
- Errors never throw: they are logged and kept in `PolicySource::error`.

## Ordering

Host system; must tick after the worlds' agents are configured (it waits for its first tick for that). The worlds' `Policy@act` reads the handles it writes.

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`PolicySources`](../components/PolicySources.md) | **RW** (readwrite) | emplace, get | host: one PolicySource per world (spec, file, step, error) |
| [`Worlds`](../components/Worlds.md) | **R** (read) | find, get | host: the world registries |
| [`RunArgs`](../components/RunArgs.md) | **R** (read) | find | host: `deterministic()` disables polling |
| [`AgentIO`](../components/AgentIO.md) | **R** (read) | find | world: the layout of the first world of a feed |
| [`PolicyHandle`](../components/PolicyHandle.md) | **W** (write) | insert_or_assign | world: the loaded policy, in every world of the feed |

## Side effects

- Reads the filesystem (directory listings, file sizes and times) and ONNX files
- Creates ONNX Runtime sessions
- Writes context variables into world registries
- Logs loads, warnings and errors

## Scenes

| Scene | Lane |
|---|---|
| `animal_terrain_view` | host.pre |
| `animal_view` | host.pre |
| `devita_view` | host.pre |
| `player_deer` | host.pre |
| `sphere_view` | host.pre |
| `sphere_view_heuristic` | host.pre |
| `vr_roller` | host.pre |
| `walker_terrain_view` | host.pre |
| `walker_view` | host.pre |
| `wheel_view` | host.pre |

## Tests

- SR.18-SR.20 tests/onnx/vr_roller.cpp

## See also

- [docs/physical-agents/inference-and-replay.md](../../../docs/physical-agents/inference-and-replay.md)

