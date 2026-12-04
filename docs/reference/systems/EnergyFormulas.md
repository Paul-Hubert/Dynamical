# EnergyFormulas

`EnergyFormulasSys` · [`src/logic/agents/humanbot_formulas.cpp`](../../../src/logic/agents/humanbot_formulas.cpp) · scope World · renderer no · folder [src/logic/agents](../folders/src/logic/agents/README.md)

The three energy formulas of a long walker rollout (docs/physical-agents/energy-formulas.md), and their checks against what Jolt applied. Eval only; nothing here feeds the reward or the physics.

## Behaviour

Only `tick`, every physics tick after `BodySync` and `Energy`. Returns unless the walker is built, dynamic and `view_truncate` is set.

On the first such tick it creates a `ContactRecorder` (a Jolt `ContactImpulseListener` that keeps every solved contact report of a step), installs it with `SetContactImpulseListener`, and keeps it in the [`ContactRecorderHandle`](../components/ContactRecorderHandle.md) context variable. Then, each tick, into `HumanBot::formulas`:

1. **Formula 1**: Lagrangian L = Σ (T − V) and body energy T + V over the 16 segments.
2. Once valid, with `settled` = episode time ≥ `stats_settle_seconds`:
   - external impulses per segment from the contact reports: normal impulses at each point, friction at the friction point, torsion about the normal; and their work.
   - **Formula 2**, recursive Newton-Euler from the leaves to the root (joints sorted deepest first once): joint force and torque from each segment's momentum change, gravity, its children and the contacts, on the start-of-step pose.
   - **Formula 3**: the drive's work from Jolt's motor lambda on the motor axes. Per joint: RNE work and drive work against the relative angular velocity.
   - checks: Newton-Euler joint force against Jolt's point lambda (`point_error`), torque against the motor where no limit is active (`torque_error_free`) and the difference where one is (`limit_torque`), what the recursion leaves on the root, contact impulses against the momentum balance, clamped angular velocity ticks, energy closure (net, tickwise, gross, and with the point constraints' work).
   - stance windows per foot as in `DeVitaStepStat` (threshold 0.05 m g on the normal impulse, debounce 3, 2 s, 0.15 s): sagittal and 3D work of hip, knee and ankle, RNE and drive, summed into the totals.
   - when settled: ΔL, ΔE, per-joint RNE and drive work split by sign, torque variation from `Energy`, ticks, seconds, metres toward the target.
3. Clears the reports and stores the state for the next tick.

The totals (`FormulaTotals`) are summed over worlds by the eval summary in `train/train_host.cpp` (`energy_formulas`).

## Parameters

None. `HumanBot::params.stats_settle_seconds`, `max_angular_velocity`.

## Components

None.

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [HumanBot](../components/HumanBot.md) | readwrite | tick | reads state, books, body, target; writes `formulas` |
| [ContactRecorderHandle](../components/ContactRecorderHandle.md) | create, readwrite | tick | made once; reports read and cleared |
| [PhysicsWorld](../components/PhysicsWorld.md) | readwrite | tick | listener installed once; gravity and constraint lambdas read |

## Side effects

Installs a contact impulse listener on the world's Jolt `PhysicsSystem` (it replaces any other listener). Relies on the world stepping on one thread (the training templates set `threads: 1`).

## Order and dependencies

After `BodySync` and `Energy`. Scenes: `humanbot_world`, `humanbot_terrain_world` (active only in eval scenes that set `view_truncate`: walker_eval, walker_terrain_eval).

## Tests

[tests/unit/humanbot.cpp](../../../tests/unit/humanbot.cpp): "Energy formulas: Newton-Euler recovers Jolt's impulses, the motor axes are Jolt's, the Lagrangian matches the bodies".
