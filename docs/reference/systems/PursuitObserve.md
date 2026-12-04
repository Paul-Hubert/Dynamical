# PursuitObserve

`PursuitObserveSys` · [`src/logic/agents/pursuit.cpp`](../../../src/logic/agents/pursuit.cpp) · scope World · renderer no · folder [src/logic/agents](../folders/src/logic/agents/README.md)

Observe phase of the pursuit fixture: the trainer's RESET, then the reward, end and observation of every dot whose decision is due.

## Behaviour

Only `tick`, as `PursuitObserve@observe`.
1. If [`AgentsReset`](../components/AgentsReset.md)`::requested`: clears it and repopulates (every dot entity destroyed, new chasers and runners made, as `Pursuit::init`).
2. `PursuitField::windows++`.
3. For every dot in entity order, skipping those already `ended`. A dot is due when it is `fresh`, is a chaser, or is a runner with (windows + phase) % `runner_every` == 0. A caught runner is handled even when not due.
   - Nearest runner distance, for a chaser when `approach_reward` ≠ 0.
   - **fresh** (first observation of its episode): reward 0, not done; observation written, `requested = true`.
   - **otherwise**: `decisions++`; old = decisions ≥ `chaser_decisions` (chaser) or `runner_decisions` (runner). Reward = the dot's accumulated reward (+1 per catch, −1 when caught), plus `alive_reward` for a runner not caught, plus for a chaser with no catch in the window `approach_reward` × (last nearest − nearest now). `done` = caught or old; `truncated` = old and not caught. Stats: `Pursuit/Catches per decision` (chasers), `Pursuit/Runner decisions` and `Pursuit/Runner caught` (runners that end). `ended = done`; reward and catches reset; observation written; `requested = true`.
4. The observation: position / field, sin and cos of the yaw, speed / (speed × sprint), stamina. The buffer `Others` lists the other dots that are not caught, nearest first, up to `others` rows: offset along the dot's forward and left / (2 × field), relative velocity along them / top speed, chaser flag, runner flag.

Ended dots are restarted or replaced by `Pursuit` at the next window start.

## Parameters

None (the `PursuitField` params).

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [PursuitDot](../components/PursuitDot.md) | readwrite, create, destroy | tick | decisions, reward, ended; repopulated on RESET |
| [AgentIO](../components/AgentIO.md) | readwrite, create, destroy | tick | reward, done, truncated, stats, observation, buffer, `requested`; repopulated on RESET |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [PursuitField](../components/PursuitField.md) | readwrite | tick | params; `windows` |
| [AgentsReset](../components/AgentsReset.md) | readwrite | tick | `find`; cleared after the RESET |
| [WorldRng](../components/WorldRng.md) | readwrite | tick | only on RESET |

## Side effects

On RESET, every agent entity is destroyed and new ones are made (the host gives them new ids).

## Order and dependencies

After `Pursuit`. Scenes: `pursuit_world` template (pursuit, pursuit_eval).

## Tests

[tests/unit/pursuit.cpp](../../../tests/unit/pursuit.cpp) PURSUIT.2 to PURSUIT.6; [tests/protocol/multi_env.cpp](../../../tests/protocol/multi_env.cpp) MA.1, MA.2 (a second RESET gives new ids).
