---
title: "EnergyFormulas"
kind: system
generated: tools/gen_reference.py
class: "EnergyFormulasSys"
scope: "World"
---
# EnergyFormulas
Eval only (`view_truncate`): the three energy formulas of a long rollout (Lagrangian, recursive Newton-Euler joint work, drive work) and their verification against what Jolt applied, summed into `HumanBot::formulas.totals`.
| | |
|---|---|
| Kind | system |
| Class | `EnergyFormulasSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/agents/humanbot.h:394`](../../../src/logic/agents/humanbot.h#L394), [`src/logic/agents/humanbot_formulas.cpp:69`](../../../src/logic/agents/humanbot_formulas.cpp#L69) |

## Functionality

Runs for a built dynamic bot with `view_truncate`. On first use it installs a `ContactImpulseListener` (`ContactRecorder`, patched Jolt) on the physics system and keeps it in the `ContactRecorderHandle` context variable; the listener records every solved contact of the step.

Formula 1: L = sum (T - V) and body energy T + V at the end of the step. Formula 2: recursive Newton-Euler from the leaves to the root on impulses over the step (start-of-step pose and inertia, no gyroscopic term), using as external impulses the recorded contact normal and friction impulses; gives each joint's force and torque. Formula 3: drive work = motor torque (`GetTotalLambdaMotor`) . mid-step relative angular velocity. It checks Newton-Euler joint forces against Jolt's point-constraint lambdas, torques against the motor (split by whether a limit lambda is active), what is left on the root, the contact impulse against the momentum balance, energy closure (with and without the point constraints' work) and counts ticks at the angular velocity clamp.

Per limb (same loading threshold and debounce as DeVitaStepStat, but from the recorded normal impulses) the sagittal and 3D work of hip/knee/ankle are summed over accepted stances. After `stats_settle_seconds` the per-tick sums (dL, dE, per-joint RNE/drive work by sign, torque variation, seconds, metres along the target direction) are added. The contact reports are cleared every tick. `train_host.cpp` sums `formulas.totals` over worlds in eval.

## Lifecycle

### `tick`

Accumulates `HumanBot::formulas`.

## Expected behaviour

- Read only: changes neither reward nor physics.
- Requires a single-threaded world (the listener vector is not locked).

## Ordering

After `BodySync` and `Energy` (reads `books.tick_torque_variation`). Templates `humanbot_world`, `humanbot_terrain_world` (active only in eval scenes with `view_truncate`, e.g. walker_eval, walker_terrain_eval).

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`HumanBot`](../components/HumanBot.md) | **RW** (readwrite) | get | writes `formulas` (FormulaBooks, totals); reads state, params, body, constraints, books, target |
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **RW** (readwrite) | find, emplace | installs the contact impulse listener; gravity |
| [`ContactRecorderHandle`](../components/ContactRecorderHandle.md) | **RW** (readwrite) | find, emplace | owns the ContactRecorder listener (defined in humanbot_formulas.cpp) |

## Side effects

- Sets the Jolt PhysicsSystem's ContactImpulseListener (once per world).

## Scenes

| Scene | Lane |
|---|---|
| `devita_train` | world |
| `devita_view` | world |
| `walker_eval` | world |
| `walker_terrain_eval` | world |
| `walker_terrain_train` | world |
| `walker_terrain_view` | world |
| `walker_train` | world |
| `walker_view` | world |

## See also

- [docs/physical-agents/energy-formulas.md](../../../docs/physical-agents/energy-formulas.md)
- [docs/physical-agents/jolt-readouts.md](../../../docs/physical-agents/jolt-readouts.md)

