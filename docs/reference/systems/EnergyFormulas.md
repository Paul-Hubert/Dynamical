# EnergyFormulas

| | |
|---|---|
| Class | `dy::EnergyFormulasSys` (`src/logic/agents/humanbot.h`, `src/logic/agents/humanbot_formulas.cpp`) |
| Registered | `src/logic/agents/humanbot_energy.cpp` — scope World, needs renderer no |
| Params | none (params: `statsSettleSeconds`) |
| Runs | world fixed lane, every tick, after `BodySync` and `Energy`; only does work in eval (`HumanBotSpawn::view_truncate`) |

## Purpose

The three energy formulas of a long rollout (docs/physical-agents/energy-formulas.md) and their verification against
what Jolt applied. Read only: nothing here feeds the reward or the physics.

## Behaviour

Returns unless built, dynamic and `view_truncate`.
1. First tick: installs a `ContactRecorder` (`JPH::ContactImpulseListener`) on the PhysicsSystem and keeps it in the
   `ContactRecorderHandle` context variable. It collects every solved contact of the next step.
2. Formula 1: Lagrangian L = sum (T - V) and body energy T + V at the end of the step.
3. With the previous tick's state: per segment the external impulse (normal lambdas at each point, linear friction at the
   friction point, torsional friction) from the recorded reports, and its work.
4. Formula 2: recursive Newton-Euler from the leaves to the root (joints sorted deepest first), on impulses over the step at
   the start-of-step pose, giving each joint's force and torque impulse and their work on the relative angular velocity.
5. Formula 3: the drive work from the motor lambdas. Verification sums: Newton-Euler force against Jolt's point lambda,
   torque against the motor with no limit active, the limits' share, contact impulse against the momentum balance, what
   the recursion leaves on the root, the energy closure (with and without the point constraints' work), clamped angular
   velocities.
6. DeVita's sagittal and 3D work per stance limb, with a stance window as `DeVitaStepStat`.
7. After the settle time: L and E deltas, per-joint works, torque variation, ticks, seconds, metres toward the target are
   added to `HumanBot::formulas.totals`.
8. Clears the reports, stores this tick's state.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `HumanBot` | context | RW | formulas written; state, books, params, constraints read |
| `PhysicsWorld` | context | RW | SetContactImpulseListener (once), gravity |
| `ContactRecorderHandle` | context | RW | emplaced once; reports read and cleared |

## Side effects

Replaces the world PhysicsSystem's contact impulse listener for the rest of the world's life (training worlds step on one
thread, which the recorder relies on).

## Interactions

After `Energy` (uses `books.tick_torque_variation`). `tools` and eval read `formulas.totals`.

## Tests and scenes

`tests/unit/humanbot.cpp` ("Energy formulas: Newton-Euler recovers Jolt's impulses, the motor axes are Jolt's, the
Lagrangian matches the bodies"); scenes `walker_eval`, `walker_terrain_eval`.
