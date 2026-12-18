---
title: "PursuitObserve"
kind: system
generated: tools/gen_reference.py
class: "PursuitObserveSys"
scope: "World"
---
# PursuitObserve

Observe phase of the pursuit: pays every due dot its reward, decides its end of episode, writes its observation and asks for a decision.

| | |
|---|---|
| Kind | system |
| Class | `PursuitObserveSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/agents/pursuit.h:111`](../../../src/logic/agents/pursuit.h#L111), [`src/logic/agents/pursuit.cpp:247`](../../../src/logic/agents/pursuit.cpp#L247) |

## Functionality

Listed as `PursuitObserve@observe` in `common/pursuit_world.json`: it runs on the last tick of every decision window (and alone, through `SystemSet::fixed_observe_only`, when the training host sends RESET).

First, when the trainer asked for a reset (`AgentsReset::requested`), it clears the flag and repopulates the world (every dot destroyed and created again, so every agent gets a new id). Then it increments `PursuitField::windows`.

For every dot in entity order that has not ended: a dot is due when it is `fresh`, is a chaser, or `(windows + phase) % runner_every == 0`; a caught runner is always processed. For a chaser with `approach_reward` != 0 it measures the distance to the nearest runner still in play.

* A fresh dot (first observation of its episode) rates no decision: reward 0, not done; it only gets an observation.
* Otherwise its decision count increases; `old` = decisions reached `chaser_decisions` / `runner_decisions`. The reward is what accumulated on the dot (`PursuitDot::reward`, the catches), plus `alive_reward` for a runner not caught, plus for a chaser that caught nothing `approach_reward x (previous nearest - nearest now)`. `done` = caught or old; `truncated` = old and not caught. Stats are pushed on `AgentIO::stats`: `Pursuit/Catches per decision` (chasers), `Pursuit/Runner decisions` and `Pursuit/Runner caught` (runners that end). `PursuitDot::ended` is set to `done`, so `Pursuit` restarts or replaces it at the next window.

In both cases the observation is written (`observe`, pursuit.cpp:63): the 6 floats of the vector and the `Others` buffer, the nearest other dots first (caught runners left out), each in the dot's forward/left frame; then `AgentIO::requested = true` so the host sends it to the trainer (or `Policies` answers it).

## Lifecycle

### `tick`

Reset when requested, then reward, end and observation of every dot that is due.

## Expected behaviour

- A caught runner sends one terminal step (done, not truncated, reward including -1) and is replaced at the next window.
- An old runner or a chaser at the end of its episode sends a truncated terminal step.
- The first observation of an episode carries reward 0.
- Runners ask for a decision every `runner_every` windows, chasers every window.

## Ordering

Observe phase: after `Pursuit` in the same tick. The training host reads `AgentIO` after it (WorldsEnvironment::gather).

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`PursuitDot`](../components/PursuitDot.md) | **RW** (readwrite) | view, get, create_entity, emplace, destroy_entity | decisions, reward, catches, nearest, fresh, ended; populate on reset destroys and recreates dots |
| [`AgentIO`](../components/AgentIO.md) | **RW** (readwrite) | view, get, emplace, create_entity, destroy_entity | writes observation, `Others` sensor, reward, done, truncated, stats, requested |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`PursuitField`](../components/PursuitField.md) | **RW** (readwrite) | get | params, `windows` counter |
| [`AgentsReset`](../components/AgentsReset.md) | **RW** (readwrite) | find | the trainer's RESET: cleared after repopulating |
| [`WorldRng`](../components/WorldRng.md) | **RW** (readwrite) | get | through `populate` on a reset |

## Side effects

- On a RESET destroys every dot and creates new ones
- Pushes trainer stats on the agents

## Scenes

| Scene | Lane |
|---|---|
| `pursuit` | world@observe |
| `pursuit_eval` | world@observe |

## Tests

- PURSUIT.* tests/unit/pursuit.cpp
- MA.* tests/protocol/multi_env.cpp

## See also

- [docs/action-agents.md](../../action-agents.md)

