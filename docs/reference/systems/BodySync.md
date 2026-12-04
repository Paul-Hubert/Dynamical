# BodySync

`BodySyncSys` · [`src/logic/agents/humanbot.cpp`](../../../src/logic/agents/humanbot.cpp) · scope World · renderer no · folder [src/logic/agents](../folders/src/logic/agents/README.md)

Reads the HumanBot ragdoll back from Jolt after each physics step: the state every observation, reward and energy book is computed from.

## Behaviour

Only `tick`, every physics tick, right after `PhysicsStep`. Returns when the walker is not built.
1. Copies every segment's position, rotation, linear and angular velocity from Jolt into `HumanBot::state`.
2. For each joint, the anchor is the child segment's origin; its velocity is (anchor − previous anchor) / h when the history is valid and h > 0. The history becomes valid.
3. Increments `HumanBot::tick` and `window_ticks`.
4. With `draw`: for every entity with [`WorldShape`](../components/WorldShape.md) and `Transform`, the shape's world pose = segment pose × local pose. It emplaces a `PhysicsPose` the first time, shifts the current pose into `prev_*`, writes the new one, and writes `Transform`.

## Parameters

None.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [WorldShape](../components/WorldShape.md) | read | tick | draw only: segment and local pose |
| [Transform](../components/Transform.md) | write | tick | draw only: world pose of the shape |
| [PhysicsPose](../components/PhysicsPose.md) | create, readwrite | tick | draw only: previous and current pose for interpolation |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [HumanBot](../components/HumanBot.md) | readwrite | tick | `state`, `tick`, `window_ticks` |
| [PhysicsWorld](../components/PhysicsWorld.md) | read | tick | body poses and velocities |

## Side effects

None beyond the above.

## Order and dependencies

After `PhysicsStep` (or after `RigPoseApply` + `PhysicsStep` in the kinematic walk), before `Energy`, `EnergyFormulas`, `Task`, `Termination`, `DeVitaStepStat`, `GaitChecks` and the Observe phase. `GaitRoutes` sets `state.history_valid = false` at each new route, so the first anchor velocity after a teleport is not a jump. Scenes: `humanbot_world`, `humanbot_terrain_world`, `rig_world`, `ik_world`, `ik_demo_world` templates.

## Tests

[tests/unit/humanbot.cpp](../../../tests/unit/humanbot.cpp) S4.1, S4.3; [tests/unit/humanbot_rig.cpp](../../../tests/unit/humanbot_rig.cpp) S5.2 to S5.5, T9.2/T9.4; [tests/unit/ik_gait.cpp](../../../tests/unit/ik_gait.cpp) GAIT.9; [tests/unit/terrain_walker.cpp](../../../tests/unit/terrain_walker.cpp).
