---
title: "Energy"
kind: system
generated: tools/gen_reference.py
class: "EnergySys"
scope: "World"
---
# Energy
After BodySync: the energy books of the physics tick just done (whole-body energy, exact motor work per joint, contact impulses), accumulated over the decision window for the energy reward.
| | |
|---|---|
| Kind | system |
| Class | `EnergySys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/agents/humanbot.h:377`](../../../src/logic/agents/humanbot.h#L377), [`src/logic/agents/humanbot_energy.cpp:42`](../../../src/logic/agents/humanbot_energy.cpp#L42) |

## Functionality

For a built dynamic bot. Computes E = sum over the 16 segments of `0.5 m v^2 + 0.5 w . I w - m g . com` (masses from the params mass and the file's percentages, world inertia from the file's principal moments scaled to the mass).

When the previous books are valid: for each joint the motor's impulse is `GetTotalLambdaMotor` along the constraint frame carried by the child body at the start of the step; its work = impulse . mid-step relative angular velocity; torque = impulse / dt, and the torque variation (|torque - previous torque| summed over joints) is accumulated. Positive and negative work are summed separately per tick (`tick_pos`, `tick_neg`) and per window (`window_pos`, `window_neg`, `window_torque_variation`, consumed and cleared by Rewards). Per segment the contact impulse is what remains of its momentum change after gravity and the joints' position-constraint impulses (`GetTotalLambdaPosition`); contact work uses the mid-step velocity. The closure residual `dE - motor - contact` is accumulated (`cum_residual`, `cum_abs_work`, reported as Energy/Closure Residual). On the first tick after a reset the per-joint work and contact impulses are zeroed. Finally the current velocities and rotations are stored for the next tick.

## Lifecycle

### `tick`

Updates `HumanBot::books`.

## Expected behaviour

- `books.valid` is false right after a reset (Rewards clears it) and true after the first tick.
- Uses the Jolt lambdas of the step just taken: must run after PhysicsStep and BodySync.

## Ordering

After `BodySync` (reads `bot.state`); before `EnergyFormulas` (torque variation), `DeVitaStepStat` (contact impulses, joint work) and `Rewards@observe`. Templates `humanbot_world`, `humanbot_terrain_world`: walker_train, walker_eval, walker_view, devita_train, devita_view (template `humanbot_world`, `resources/scenes/common/humanbot_world.json`); walker_terrain_train, walker_terrain_eval, walker_terrain_view (template `humanbot_terrain_world`).

## Components (read / write)

_None._

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`HumanBot`](../components/HumanBot.md) | **RW** (readwrite) | get | writes `books` (EnergyBooks); reads state, params, body, constraints |
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **R** (read) | find, emplace | gravity from the config |

## Side effects

- Reads Jolt constraint lambdas.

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

## Tests

- tests/unit/humanbot_joints.cpp

## See also

- [docs/physical-agents/physics.md](../../../docs/physical-agents/physics.md)
- [docs/physical-agents/energy-formulas.md](../../../docs/physical-agents/energy-formulas.md)
- [docs/physical-agents/jolt-readouts.md](../../../docs/physical-agents/jolt-readouts.md)

