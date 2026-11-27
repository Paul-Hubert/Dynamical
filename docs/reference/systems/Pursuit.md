# Pursuit

| | |
|---|---|
| Class | `dy::PursuitSys` (`src/logic/agents/pursuit.h`, `src/logic/agents/pursuit.cpp`) |
| Registered | `src/logic/agents/pursuit.cpp` (`registerPursuit`) — scope World, needs renderer no; made with its params |
| Params | `field` (float, 20): half side of the square, m; `chasers` (int, 2); `runners` (int, 4); `catch_radius` (float, 1); `speed` (float, 3) m/s for a speed action of 1; `sprint` (float, 1.7) times that; `turn_rate` (float, 3) rad/s; `stamina_drain` (0.5/s); `stamina_gain` (0.15/s); `chaser_decisions` (int, 300): a chaser's episode; `runner_decisions` (int, 200): a runner's old age; `runner_every` (int, 2, >= 1): windows between a runner's decisions; `alive_reward` (float, 0.01); `others` (int, 8, >= 1): buffer rows; `runners_still` (bool, false); `approach_reward` (float, 0) |
| Runs | world fixed lane, every tick, after `TrainerActions@act`, before `PursuitObserve@observe` (`pursuit_world`: 60 Hz, decisions at 10 Hz) |

## Purpose

The fixture of several agents in one world (docs/action-agents.md): Unity's Predator and Prey as points on a square
field, no physics. Agents are entities with `PursuitDot` + an `AgentIO` component of two behaviours, `Chaser` and
`Runner`, with a vector and a buffer observation, continuous and discrete actions, agents that die and are born with
another id, and a behaviour that decides at half the rate of the other.

## Behaviour

**preinit**: emplaces `PursuitField` with the params, and `AgentsReset` when absent (which tells the host the world has
component agents before any exists).

**init**: `populate`: destroys any dots, creates `chasers` chasers and `runners` runners: each a new entity with a
`PursuitDot` placed uniformly on the field with a random yaw, full stamina, a random runner phase, and an `AgentIO`
configured as `Chaser` / `Runner` with 6 observations, 2 continuous actions, one discrete branch of 2 (walk, sprint) and a
buffer `Others` of `others` rows of 6.

**tick**, on the first tick of a window (`tick % decision_period == 0`):
1. Dots whose terminal step went out (`ended`): a chaser is placed again (same entity and id, `AgentIO` cleared); a runner
   is destroyed and a new one spawned (`births++`).
2. Actions: speed = (a0 + 1) / 2 in [0, 1] (no action reads as -1: at rest), turn = a1 in [-1, 1], sprint = branch 0 is 1;
   a dot without a decision this episode (`fresh`) or a still runner stays at rest.

Every tick: caught dots stop; stamina drains while sprinting, recovers otherwise; yaw turns by turn x `turn_rate`; the dot
moves forward at speed x `speed` (x `sprint` while sprinting with stamina), clamped to the field; velocity from the move.
Then every chaser within `catch_radius` of an uncaught runner catches it: runner `caught`, -1 to the runner, +1 to the
chaser, `catches` counted.

Dots are always processed in entity order (a view's order changes with destroyed entities).

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `PursuitField` | context | RW | emplace (preinit); births, catches |
| `AgentsReset` | context | W | emplace when absent |
| `PursuitDot` | component | RW | create_entity, emplace, view, get, destroy_entity |
| `AgentIO` | component | RW | emplace (configure); action and discrete read; cleared on a chaser restart |
| `WorldClock` | context | R | tick, decision_period |
| `WorldRng` | context | RW | placement and phase draws |

## Side effects

Creates and destroys entities (runners are born with a new entity: the host gives them a new id).

## Interactions

`PursuitObserve` rates, ends and observes the dots at the end of the window and sets `ended`. The host (or `Policies`, or
`pursuitHeuristic` in tests) writes the actions.

## Tests and scenes

`tests/unit/pursuit.cpp` (PURSUIT.1 to PURSUIT.6), `tests/protocol/multi_env.cpp` (MA.1 to MA.4), `tests/onnx/agent_policy.cpp`
(AP.3); scenes `pursuit`, `pursuit_eval`; `tools/train_sphere.py --scene pursuit`.
