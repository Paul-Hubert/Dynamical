# BodySync

| | |
|---|---|
| Class | `dy::BodySyncSys` (`src/logic/agents/humanbot.h`, `src/logic/agents/humanbot.cpp`) |
| Registered | `src/logic/agents/humanbot.cpp` — scope World, needs renderer no |
| Params | none |
| Runs | world fixed lane, every tick, right after `PhysicsStep`; before `Energy`, `EnergyFormulas`, `Task`, `Termination`, `GaitChecks` and the Observe phase |

## Purpose

Copies the ragdoll's Jolt state into `HumanBot::state`, the input of every observation, reward and check.

## Behaviour

Returns when not built. Otherwise:
1. Reads position, rotation, linear and angular velocity of each segment body.
2. For each joint, the anchor is the child segment's origin; its velocity is the finite difference with the last tick
   (`(anchor - anchor_previous) / h`) when the history is valid and `h > 0`. `history_valid = true` afterwards (a reset or
   `GaitRoutes` clears it, so the first velocity after a teleport is not a spike).
3. `tick++`, `window_ticks++`.
4. With `draw`: for each `WorldShape` + `Transform`, its world pose = segment pose x local pose; the `PhysicsPose` (emplaced
   the first time) shifts current to previous and takes the new pose, so the viewer interpolates.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `HumanBot` | context | RW | state, tick, window_ticks |
| `PhysicsWorld` | context | R | body interface reads |
| `WorldShape` | component | R | view (draw only) |
| `Transform` | component | W | view |
| `PhysicsPose` | component | RW | try_get, emplace |

## Side effects

None outside the registry.

## Interactions

After `PhysicsStep`. Everything that reads `HumanBot::state` after the step depends on it: `Energy`, `DeVitaStepStat`,
`EnergyFormulas`, `Task`, `Termination`, `Rewards`, `Observation`, `GaitChecks`.

## Tests and scenes

`tests/unit/humanbot.cpp`, `tests/unit/humanbot_rig.cpp` (T9.2, T9.4: no reset spike), `tests/unit/ik_gait.cpp` (GAIT.9).
