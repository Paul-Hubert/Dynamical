# ModelWatcher

| | |
|---|---|
| Class | `dy::ModelWatcherSys` (`src/onnx/policy_systems.h`, `src/onnx/policy_systems.cpp`) |
| Registered | `src/onnx/policy_systems.cpp` (`registerPolicySystems`, only in mains linking `dynamical_onnx`) — scope Host, needs renderer no |
| Params | `model` (string, ""): the spec of every world; `models` (object `{ "<world index>": <spec> }`, {}): per-world overrides; `poll` (float, 2.0): seconds of wall clock between polls; `deterministic` (bool, true) |
| Runs | host pre in the viewer scenes, before `WorldStepper` (the policy is in place before the worlds tick) |

## Purpose

The viewer's policy loader: it gives each world a `PolicyHandle` from a file or from the newest checkpoint of a
training run, and keeps following a run while it trains, so that a viewer shows the latest policy.

A spec is `<file.onnx>`, or `latest:<dir>` for the `<behavior>-<step>.onnx` of the largest step in `dir`. One path
component of `dir` may contain `*` (`latest:runs/*/WheelRoller`): the newest checkpoint of the matching run whose newest
checkpoint was written last. `latest:<dir>|<file.onnx>` loads the file while no checkpoint exists.

## Behaviour

**Constructor**: reads the params and emplaces `PolicySources` in the host context.

**tick**:

1. First tick (`first()`): host systems `init` before the worlds make their agents, so the work waits for the first
   tick. `PolicySources::worlds` is sized to the number of worlds (`Worlds` context variable, 0 without it). Each
   world's spec is its override or `model`; worlds with the same spec share a feed (one session). A `latest:` spec is
   split into `dir` and `fallback`. Each feed is loaded: a plain file directly (its step from the name, -1 without),
   a `latest:` feed from `latest(dir)`, else its fallback, else an error in the feed's sources and a warning.
2. `load(feed, file, step)`: the layout comes from the `AgentIO` context variable of the feed's first world; without
   one (or with `observation_size` 0) the feed fails (`world <i> has no agent`). `makePolicyHandle(file, io,
   deterministic)` makes a `PolicyRunner` (no sensors, no branches) or a shared `AgentPolicy`; the handle is
   `insert_or_assign`ed in every world of the feed and their `PolicySource` updated (file, step, error cleared). A
   `PolicyError` is written to the sources and logged.
3. Later ticks: nothing when no feed is a `latest:` one, or in fixed-clock runs (`RunArgs::deterministic()`), or before
   `poll` seconds of wall clock since the last poll. Otherwise, for each `latest:` feed: the newest file; when it
   differs from the loaded one, it is loaded only once two polls in a row see the same file with the same size and
   write time (the trainer may still be writing it).

`latest(dir)` (static): without a `*` the largest step of `dir`; with one, the directories of the base matching the
pattern (as a regex), the rest of the path in each, and the most recently written newest checkpoint among them.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `PolicySources` | context | RW | emplace (constructor), get, per-world entries written |
| `Worlds` | context | R | find (first tick), get (load) |
| `AgentIO` | context | R | find in the first world registry of a feed |
| `PolicyHandle` | context | W | insert_or_assign in each world registry of a feed |
| `RunArgs` | context | R | find |

## Side effects

- File system: lists checkpoint folders, reads file sizes and times every `poll` seconds, loads `.onnx` files with ONNX
  Runtime.
- Writes into the worlds' registries from the host thread, between world steps.
- Logs loads (file, step, layout, worlds), warnings and errors.

## Interactions

- `Policy@act` in the worlds runs the injected handle; `SphereView` reads `PolicySources` for its panel.
- Must come before `WorldStepper` in the host list so the handle is there for the first world ticks.

## Tests and scenes

`SR.15` (`tests/onnx/policy_runner.cpp`: `latest` picks the largest step and, across runs, the most recent run);
`SR.18` (`tests/onnx/vr_roller.cpp`: in `vr_roller` it comes before `WorldStepper`).
