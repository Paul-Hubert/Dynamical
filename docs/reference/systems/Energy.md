# Energy

`EnergySys` · [`src/logic/agents/humanbot_energy.cpp`](../../../src/logic/agents/humanbot_energy.cpp) · scope World · renderer no · folder [src/logic/agents](../folders/src/logic/agents/README.md)

The energy books of the HumanBot walker for the physics tick just done (docs/physical-agents/physics.md, docs/physical-agents/jolt-readouts.md): exact joint work from Jolt's motor impulses, contact impulses from the momentum balance, and a closure check. The window sums feed the energy reward in `Rewards`; `DeVitaStepStat` reads the per-joint values.

## Behaviour

Only `tick`, every physics tick after `BodySync`. Returns when the walker is not built or is kinematic. Writes `HumanBot::books`:
1. Whole-body energy E = Σ (½ m v² + ½ ωᵀ I ω − m g·com) over the 16 segments, with masses and world inertias at the episode's `total_mass`.
2. When the books are valid (from the second tick of the episode on):
   - per joint: motor axes = the constraint frame carried by the child at the start of the step (`GetConstraintToBody2`); motor impulse = `GetTotalLambdaMotor` on those axes; torque = impulse / h; work = impulse · (mean relative angular velocity over the step). Positive and negative work are summed separately. The torque change since the last tick (norm) adds to the torque variation.
   - per segment: contact impulse = m Δv − m g h − the joints' point impulses on it (`GetTotalLambdaPosition`, + on the child, − on the parent); contact work = impulse · mean velocity.
   - `tick_pos`, `tick_neg`, `tick_motor`, `tick_contact`, `tick_energy` (ΔE), `tick_residual` = ΔE − motor − contact; `window_pos`, `window_neg`, `window_torque_variation` accumulate; `cum_abs_work`, `cum_residual`, `cum_net_residual` accumulate over the run.
3. Otherwise the per-joint values, torque variation and contact impulses are zeroed.
4. Stores E and this tick's velocities and rotations; `valid = true`.

`resetHumanBot` sets `valid = false` and zeroes the window sums at each episode start; `Rewards` zeroes the window sums after each window.

## Parameters

None.

## Components

None.

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [HumanBot](../components/HumanBot.md) | readwrite | tick | reads state, body, params, constraints; writes `books` |
| [PhysicsWorld](../components/PhysicsWorld.md) | read | tick | gravity; constraint lambdas |

## Side effects

None.

## Order and dependencies

After `PhysicsStep` and `BodySync`; before `DeVitaStepStat`, `EnergyFormulas` (torque variation) and `Rewards@observe`. Scenes: `humanbot_world`, `humanbot_terrain_world`.

## Tests

[tests/unit/humanbot.cpp](../../../tests/unit/humanbot.cpp) energy formulas test (motor axes are Jolt's), torque-rate term; [tests/unit/humanbot_rig.cpp](../../../tests/unit/humanbot_rig.cpp) S7.5 (closure of the books under random actions).
