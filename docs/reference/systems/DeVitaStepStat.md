# DeVitaStepStat

`DeVitaStepStatSys` · [`src/logic/agents/humanbot_energy.cpp`](../../../src/logic/agents/humanbot_energy.cpp) · scope World · renderer no · folder [src/logic/agents](../folders/src/logic/agents/README.md)

DeVita's protocol, as Unity's `DeVitaStepStat`: per stance of each foot, the sagittal positive and negative work of the hip, knee and ankle, summed over the episode for the `DeVita/*` stats (the ratio of negative to positive work), and a step count.

## Behaviour

Only `tick`, every physics tick after `Energy`. Returns unless the walker is built, dynamic, the energy books are valid, and either `energy_weight > 0` or `view_truncate` (eval measures every policy).
- Stance load threshold: 0.05 × `total_mass` × 9.81 N. A foot is loaded when the vertical part of its contact impulse (from `Energy`) / h reaches it.
- Sagittal axis: up × (horizontal direction from the spine to the target). Each tick, for the limb's three joints, w = (torque · axis)(ω · axis) h, split by sign.
- A `StanceWindow` per foot (debounce 3 ticks, longest stance 2 s, dropped beyond): the window opens at the first loaded tick of a debounced run and closes at the last. When it closes, a stance of 0.15 s or more counts as a step (`strikes`); if it also started after `stats_settle_seconds`, its work is added to `sum_pos`, `sum_neg` and `stances`.

The stats are published by `resetHumanBot` at the next episode start (only with 4 or more stances and positive work), which also adds them to the run totals `total_pos`, `total_neg`, `total_stances` read by the eval summary (`train/train_host.cpp`).

## Parameters

None. From `HumanBot::params`: `energy_weight`, `stats_settle_seconds` (2), `total_mass`.

## Components

None.

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [HumanBot](../components/HumanBot.md) | readwrite | tick | reads `books`, state, target, params; writes `devita` |

## Side effects

None.

## Order and dependencies

After `Energy` (joint work and contact impulses of the same tick). Its `strikes` are read by the eval legs (`Task`, `Termination`). Scenes: `humanbot_world` (devita_train, devita_view, walker_*), `humanbot_terrain_world`.

## Tests

[tests/unit/humanbot.cpp](../../../tests/unit/humanbot.cpp): a DeVita stance window runs from the first loaded tick to the last; DeVita's episode stats leave with the reset. [tests/unit/terrain_walker.cpp](../../../tests/unit/terrain_walker.cpp) TW.11 (strikes per leg).
