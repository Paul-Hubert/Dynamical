# PursuitObserve

| | |
|---|---|
| Class | `dy::PursuitObserveSys` (`src/logic/agents/pursuit.h`, `src/logic/agents/pursuit.cpp`) |
| Registered | `src/logic/agents/pursuit.cpp` — scope World, needs renderer no |
| Params | none (reads `PursuitField::params`) |
| Runs | world fixed lane, `PursuitObserve@observe` (last tick of each window), after `Pursuit` |

## Purpose

The Observe phase of the pursuit fixture: reward, end and observation of every dot due for a decision.

## Behaviour

1. When `AgentsReset::requested` (the trainer's RESET): clears it and repopulates (every dot destroyed and created again,
   so every agent gets a new id).
2. `windows++`.
3. For every dot not `ended`, due when fresh, a chaser, a runner on its phase (`(windows + phase) % runner_every == 0`), or
   just caught:
   - a chaser with `approach_reward`: distance to the nearest uncaught runner;
   - **fresh**: the first observation rates no decision: reward 0, not done; observation written; `requested = true`;
   - otherwise `decisions++`; old = decisions reached `chaser_decisions` / `runner_decisions`; reward = what accrued
     since the last decision (+`alive_reward` for an uncaught runner) (+ `approach_reward` x metres closer, unless a catch
     happened); `done = caught || old`, `truncated = !caught && old`; stats `Pursuit/Catches per decision` (chasers),
     `Pursuit/Runner decisions` and `Pursuit/Runner caught` (ended runners); `ended = done`; observation written;
     `requested = true`.
4. Observation: position over the field's half side, sin and cos of the yaw, speed over the sprint speed, stamina; the
   `Others` buffer lists the other uncaught dots nearest first, in the dot's own frame (forward, left), relative velocity,
   chaser / runner flags.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `PursuitField` | context | RW | windows; params read |
| `AgentsReset` | context | RW | find; requested read and cleared |
| `PursuitDot` | component | RW | view, get; destroyed and created on RESET |
| `AgentIO` | component | RW | observation, sensors[0], reward, done, truncated, stats, requested; emplaced on RESET |
| `WorldRng` | context | RW | on RESET (placement) |

## Side effects

On RESET destroys and recreates every dot entity.

## Interactions

The host sends every agent with `requested` set (and every done one), clears `requested` and its stats. `Pursuit` restarts
or replaces ended dots at the start of the next window.

## Tests and scenes

`tests/unit/pursuit.cpp` (PURSUIT.2 asking rates, PURSUIT.3 catches, PURSUIT.4 old age and time, PURSUIT.5 the buffer),
`tests/protocol/multi_env.cpp` (MA.1, MA.2).
