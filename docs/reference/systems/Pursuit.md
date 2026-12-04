# Pursuit

`PursuitSys` · [`src/logic/agents/pursuit.cpp`](../../../src/logic/agents/pursuit.cpp) · scope World · renderer no · folder [src/logic/agents](../folders/src/logic/agents/README.md)

The pursuit fixture (docs/action-agents.md, several agents in a world): Unity's Predator and Prey as points on a square field, with no physics. It covers what the sandbox asks of the training host. A world holds agents of two behaviours (`Chaser`, `Runner`) as [`AgentIO`](../components/AgentIO.md) components, with a vector and a buffer observation and continuous and discrete actions. Agents die and are born with another id, and one behaviour decides at half the rate of the other.

## Behaviour

**Construction.** Reads [`PursuitParams`](../components/PursuitField.md) from the system's params (`runner_every` and `others` at least 1).

**preinit.** Emplaces [`PursuitField`](../components/PursuitField.md) with the params, and [`AgentsReset`](../components/AgentsReset.md) when the world has none. That flag tells the host this world has component agents before any exists.

**init.** `populate`: destroys every entity with a [`PursuitDot`](../components/PursuitDot.md), then makes `chasers` chasers and `runners` runners. Each is an entity with a `PursuitDot` (random position in the square, random yaw, full stamina, a random phase in [0, runner_every)) and an `AgentIO` configured as `Chaser` or `Runner` with 6 observations, 2 continuous actions, one discrete branch of 2, and a buffer `Others` of `others` rows of 6.

**tick**, every physics tick:
1. On the first tick of a window (`tick % decision_period == 0`):
   - dots whose terminal step went out (`ended`): a chaser is placed again in place (same entity and id; its `AgentIO` done, truncated, reward, action and discrete cleared); a runner's entity is destroyed and a new runner is spawned (`births++`).
   - every dot takes its held action: speed = (a0 + 1) / 2 clamped to 0..1 (a missing or non-finite a0 counts as −1: speed 0), turn = a1 clamped to −1..1, sprint = discrete 1. A dot with no decision yet in its episode (`fresh`), and runners when `runners_still`, stay at rest.
2. Motion of every dot not caught: stamina drains at `stamina_drain`/s while sprinting with stamina left, else refills at `stamina_gain`/s; yaw += turn × `turn_rate` × h; it moves forward at speed × `speed` (× `sprint` when sprinting), clamped to the square; velocity is the displacement / h. A caught runner stands still.
3. Catches: each chaser within `catch_radius` of a runner not yet caught catches it: runner `caught`, reward −1; chaser +1, `catches++`; `PursuitField::catches++`.

Dots are always visited in sorted entity order, so two runs of a seed are the same.

## Parameters

| Param | Default | Meaning |
|---|---|---|
| `field` | 20 | half side of the square, m |
| `chasers` | 2 | per world |
| `runners` | 4 | per world |
| `catch_radius` | 1 | m |
| `speed` | 3 | m/s for a speed action of 1 |
| `sprint` | 1.7 | speed factor while sprinting |
| `turn_rate` | 3 | rad/s for a turn action of 1 |
| `stamina_drain` | 0.5 | per second of sprint |
| `stamina_gain` | 0.15 | per second otherwise |
| `chaser_decisions` | 300 | a chaser's episode |
| `runner_decisions` | 200 | a runner's old age, in its own decisions |
| `runner_every` | 2 | windows between two decisions of a runner |
| `alive_reward` | 0.01 | a runner's, per decision it is not caught in |
| `others` | 8 | rows of the buffer |
| `runners_still` | false | runners do not move (a check of the chasers' learning) |
| `approach_reward` | 0 | a chaser's, per metre closer to the nearest runner |

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [PursuitDot](../components/PursuitDot.md) | create, readwrite, destroy | init, tick | the dots: made, moved, caught, replaced |
| [AgentIO](../components/AgentIO.md) | create, readwrite, destroy | init, tick | one per dot: configured; actions read; cleared for a restarting chaser |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [PursuitField](../components/PursuitField.md) | create, readwrite | preinit, tick | params; catches and births counted |
| [AgentsReset](../components/AgentsReset.md) | create | preinit | when absent |
| [WorldClock](../components/WorldClock.md) | read | tick | window start |
| [WorldRng](../components/WorldRng.md) | readwrite | init, tick | positions, yaws, phases |

## Side effects

Creates and destroys agent entities; random draws.

## Order and dependencies

After `TrainerActions@act` (or `Policies@act` in pursuit_eval), which provides the actions it reads at the window start; before `PursuitObserve@observe`. Scenes: `pursuit_world` template (pursuit, pursuit_eval).

## Tests

[tests/unit/pursuit.cpp](../../../tests/unit/pursuit.cpp) PURSUIT.1 to PURSUIT.6; [tests/protocol/multi_env.cpp](../../../tests/protocol/multi_env.cpp) MA.1 to MA.4; [tests/onnx/agent_policy.cpp](../../../tests/onnx/agent_policy.cpp) AP.1, AP.3.
