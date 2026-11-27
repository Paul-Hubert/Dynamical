# Energy

| | |
|---|---|
| Class | `dy::EnergySys` (`src/logic/agents/humanbot.h`, `src/logic/agents/humanbot_energy.cpp`) |
| Registered | `src/logic/agents/humanbot_energy.cpp` (`registerHumanBotEnergy`) — scope World, needs renderer no |
| Params | none |
| Runs | world fixed lane, every tick, right after `BodySync` (needs the post-step state), before `EnergyFormulas`, `DeVitaStepStat` and `Rewards` |

## Purpose

The energy books of each physics step (docs/physical-agents/physics.md): what the motors did, what the ground did, and
whether the two add up to the change in the body's energy. Feeds the energy reward and DeVita's stats.

## Behaviour

Returns when not built or kinematic.
1. Whole-body energy E = sum over the 16 segments of translational and rotational kinetic energy (inertia scaled by
   `totalMass / file mass`, rotated to the world) minus m g . centre of mass.
2. When the books are valid (from the second tick of an episode):
   - per joint: the motor axes are the constraint frame carried by the child at the start of the step
     (`GetConstraintToBody2`); motor impulse = `GetTotalLambdaMotor` on those axes; work = impulse . relative angular
     velocity at mid step; torque = impulse / dt. Positive and negative work summed apart; torque variation = sum of
     |torque change| over joints;
   - per segment: contact impulse = m dv - m g dt minus the joints' point lambdas (child +, parent -); contact work with the
     mid-step velocity;
   - tick and window sums, residual = dE - motor work - contact work, cumulative absolute work and residuals.
   Otherwise the joint work is zeroed.
3. Stores E and the velocities and rotations for the next tick.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `HumanBot` | context | RW | books written; state, params, constraints read |
| `PhysicsWorld` | context | R | config().gravity |

## Side effects

Reads Jolt constraint lambdas; nothing is changed in the simulation.

## Interactions

`Rewards` uses `window_pos`, `window_neg`, `window_torque_variation` and zeroes them; `DeVitaStepStat` uses the joint work
and contact impulses; `EnergyFormulas` adds `tick_torque_variation` to its totals. A reset invalidates the books.

## Tests and scenes

`tests/unit/humanbot.cpp` (energy formulas, torque-rate term), `tests/unit/humanbot_rig.cpp` (S7.5 closure of the energy
books under random actions).
