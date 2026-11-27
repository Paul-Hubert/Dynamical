# DeVitaStepStat

| | |
|---|---|
| Class | `dy::DeVitaStepStatSys` (`src/logic/agents/humanbot.h`, `src/logic/agents/humanbot_energy.cpp`) |
| Registered | `src/logic/agents/humanbot_energy.cpp` — scope World, needs renderer no |
| Params | none (params: `statsSettleSeconds`, `energyBonusWeight`) |
| Runs | world fixed lane, every tick, after `Energy` and `Termination` (template order), before the Observe phase |

## Purpose

DeVita's protocol (Unity's `DeVitaStepStat`): per stance of a leg, the sagittal positive and negative work of its hip,
knee and ankle, and over an episode the ratio of negative to positive work.

## Behaviour

Runs only when built, dynamic, the energy books are valid and either the energy reward is on or the run is an eval
(`view_truncate`). Sagittal axis = up x (horizontal direction to the target). For each leg:
1. Loaded when the foot's contact normal force (contact impulse y / dt from `Energy`) is at least 0.05 x m g.
2. This tick's sagittal work of the three joints, (torque . axis)(omega . axis) dt, split by sign.
3. `StanceWindow::step` with a debounce of 3 ticks and a 2 s cap: a stance opens at its first loaded tick and closes at its
   last; when it ends, one of 0.15 s or more counts as a step (`strikes++`), and when it also started after the settle time
   its work is added to the episode's sums and `stances++`.

The stats (`DeVita/NegPos ratio`, per-stance work, accepted stances) are published by `resetHumanBot` at the next episode
start, and added to the run totals.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `HumanBot` | context | RW | devita written; books, state, target, params read |

## Side effects

None.

## Interactions

After `Energy`. `Task` and `Termination` use `devita.strikes` for the eval walk legs.

## Tests and scenes

`tests/unit/humanbot.cpp` ("A DeVita stance window runs from the first loaded tick to the last", "DeVita's episode stats
leave with the reset"); scene `devita_view`.
