---
title: "Pursuit"
kind: system
generated: tools/gen_reference.py
class: "PursuitSys"
scope: "World"
---
# Pursuit

The pursuit fixture: chasers and runners as points on a square field, agents of two behaviours (`Chaser`, `Runner`) that are AgentIO components, born, caught and replaced.

| | |
|---|---|
| Kind | system |
| Class | `PursuitSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/agents/pursuit.h:98`](../../../src/logic/agents/pursuit.h#L98), [`src/logic/agents/pursuit.cpp:138`](../../../src/logic/agents/pursuit.cpp#L138), [`src/logic/agents/pursuit.cpp:167`](../../../src/logic/agents/pursuit.cpp#L167) |

## Parameters

Read from the scene's `params` of the system.

| Name | Type | Default | Description |
|---|---|---|---|
| `field` | float | 20 | Half side of the square field, m. Positions are clamped to [-field, field]. |
| `chasers` | int | 2 | Chasers created per world by `populate`. |
| `runners` | int | 4 | Runners created per world; a caught or old runner is replaced by a new one. |
| `catch_radius` | float | 1 | A chaser closer than this (m) to a runner catches it. |
| `speed` | float | 3 | m/s for a speed of 1 (speed action 1). |
| `sprint` | float | 1.7 | Speed multiplier while sprinting with stamina left. |
| `turn_rate` | float | 3 | rad/s for a turn action of 1. |
| `stamina_drain` | float | 0.5 | Stamina lost per second of sprint (of a full stamina). |
| `stamina_gain` | float | 0.15 | Stamina regained per second when not sprinting. |
| `chaser_decisions` | int | 300 | Decisions in a chaser's episode (truncation). |
| `runner_decisions` | int | 200 | A runner's old age in its own decisions (truncation, then it is replaced). |
| `runner_every` | int | 2 | Windows between two decisions of a runner (clamped to >= 1). Chasers decide every window. |
| `alive_reward` | float | 0.01 | A runner's reward per decision it is not caught in. |
| `others` | int | 8 | Rows of the `Others` buffer sensor (clamped to >= 1). |
| `runners_still` | bool | false | Runners do not move whatever they decide (a check that chasers learn). |
| `approach_reward` | float | 0 | A chaser's reward per metre it came closer to the nearest runner since its last decision (dense check). |

## Functionality

Unity's Predator / Prey re-made as points without physics. It is the fixture of what the sandbox asks of the training host (docs/action-agents.md, several agents in a world): agents of two behaviours in one world, a vector and a buffer observation, continuous plus discrete actions, agents that die and are born with another id, and a behaviour (`Runner`) that decides at a lower rate than the other.

Every dot is an entity with a `PursuitDot` and an `AgentIO` component (`spawn`, pursuit.cpp:33). The AgentIO is configured as behaviour `Chaser` or `Runner`, 6 vector observations (`PursuitObs`: position over the field, sin/cos of the yaw, speed over the sprint speed, stamina), 2 continuous actions (speed in -1..1 mapped to 0..1, turn -1..1), one discrete branch of 2 (0 walk, 1 sprint) and a buffer sensor `Others` of `others` rows x 6 (relative position and velocity in the dot's forward/left frame, chaser / runner flags). Each dot draws a random `phase` that offsets its decision window when `runner_every` > 1.

`tick` runs every fixed tick. On the first tick of a decision window (`WorldClock::tick % decision_period == 0`, pursuit.cpp:175) it first handles the dots whose terminal step went out with the last window (`PursuitDot::ended`): a chaser is placed again at a random spot (`place`) and its AgentIO cleared (same entity, so same id); a runner's entity is destroyed and a new runner spawned (a new entity, so the host gives it a new id), counting `PursuitField::births`. Then every dot reads its held action from `AgentIO::action` / `discrete` (non finite values become 0 turn / stopped); a dot whose episode has had no decision yet (`fresh`), or a runner when `runners_still`, stays at rest.

Then, every tick, each dot that is not caught integrates stamina (drain while sprinting with stamina > 0, gain otherwise), yaw (`turn * turn_rate`), and position along its forward (`(-sin yaw, -cos yaw)`) at `speed * (sprint ? sprint : 1)`, clamped to the field; velocity is the actual displacement over dt. Finally every chaser within `catch_radius` of a runner that is not caught catches it: the runner gets `caught`, -1 reward, the chaser +1 and a catch, and `PursuitField::catches` counts it. Rewards accumulate on the dot until `PursuitObserve` pays them out.

Dots are always walked in entity order (`dots()`, sorted) because a view's order changes when entities are destroyed: this keeps worlds deterministic.

Used by `resources/scenes/common/pursuit_world.json` (template `pursuit_world`, 60 Hz physics, 10 Hz control), i.e. scenes `pursuit` (training) and `pursuit_eval` (where `TrainerActions@act` is replaced by `Policies@act`).

## Lifecycle

### `preinit`

Emplaces the `PursuitField` context variable with the parsed params, and `AgentsReset` if absent (its presence tells the training host the world has component agents before any exists).

### `init`

`populate`: destroys any existing dots and creates `chasers` chasers then `runners` runners at random places.

### `tick`

On a window's first tick: respawn ended runners, restart ended chasers, read the actions. Every tick: move the dots, then the catches.

## Expected behaviour

- A world always holds `chasers` chasers; runners are replaced one for one (a caught or old runner leaves at the next window and a new entity comes in).
- A chaser keeps its entity (and so its trainer id) across episodes; a runner gets a new entity per life.
- Dots without a decision in the current episode do not move.
- Positions stay within [-field, field] on both axes.
- Deterministic for a given world seed: all randomness comes from `WorldRng`, entities are processed in sorted order.

## Ordering

Runs after `TrainerActions@act` / `Policies@act` (the actions must be written before the first tick of the window reads them) and before `PursuitObserve@observe`, which pays the rewards accumulated here. No physics step is involved.

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`PursuitDot`](../components/PursuitDot.md) | **RW** (readwrite) | view, get, emplace, destroy_entity, create_entity | position, yaw, velocity, stamina, held action, rewards, catches, caught / ended flags; created by `spawn`, destroyed with an ended runner |
| [`AgentIO`](../components/AgentIO.md) | **RW** (readwrite) | view, get, emplace, create_entity, destroy_entity | component agent of each dot: reads `action` and `discrete`; on a chaser restart clears `done`, `truncated`, `reward`, `action`, `discrete`; configured on spawn (behaviour, branch, `Others` buffer) |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`PursuitField`](../components/PursuitField.md) | **RW** (readwrite) | emplace, get | params, `births` and `catches` counters |
| [`AgentsReset`](../components/AgentsReset.md) | **W** (write) | find, emplace | emplaced in preinit when missing |
| [`WorldClock`](../components/WorldClock.md) | **R** (read) | get | `tick % decision_period` marks the first tick of a window |
| [`WorldRng`](../components/WorldRng.md) | **RW** (readwrite) | get | places, yaws, phases of new dots |

## Side effects

- Creates and destroys entities (dots)
- Randomness from the world's `WorldRng`

## Scenes

| Scene | Lane |
|---|---|
| `pursuit` | world |
| `pursuit_eval` | world |

## Tests

- PURSUIT.* tests/unit/pursuit.cpp
- MA.* tests/protocol/multi_env.cpp

## See also

- [docs/action-agents.md](../../action-agents.md)

