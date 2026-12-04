# RigPoseApply

`RigPoseApplySys` · [`src/logic/agents/ik.cpp`](../../../src/logic/agents/ik.cpp) · scope World · renderer no · folder [src/logic/agents](../folders/src/logic/agents/README.md)

Puts the rig's pose on the physics bodies: forward kinematics of every `RigPose` onto the kinematic Jolt bodies of the world's `HumanBot`, so that the physics step, `BodySync` and everything downstream (observations, recordings, checks) see the kinematic walk as bodies.

## Behaviour

Only `tick`.
- Returns when there is no `HumanBot` context variable or it is not built.
- If the `HumanBot` is not kinematic (`HumanBotSpawn` `"motion": "kinematic"`), logs `RigPoseApply: the HumanBot is not kinematic` once per process (a function-level static, shared by all worlds) and returns.
- For every entity with `Rig` and `RigPose`: `RigModel::forward` gives each segment's world pose (pelvis from `root_position`/`root_rotation`, joints in parent-first order). Segment i goes to `HumanBot::bodies[i]`: with `teleport` set or a tick length h ≤ 0, `SetPositionAndRotation` (activating the body); otherwise `MoveKinematic` over h, so the bodies get the velocities that bring them there. Then `teleport` is cleared.

## Parameters

None.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [Rig](../components/Rig.md) | read | tick | `RigModel` for forward kinematics |
| [RigPose](../components/RigPose.md) | readwrite | tick | the pose; `teleport` cleared |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [HumanBot](../components/HumanBot.md) | read | tick | `built`, `kinematic`, `bodies` |
| [PhysicsWorld](../components/PhysicsWorld.md) | readwrite | tick | body interface: moves the bot's bodies |

## Side effects

- Moves the `HumanBot`'s Jolt bodies (kinematic moves or teleports).
- One error log line per process when the bot is not kinematic.

## Order and dependencies

After [Fabrik](Fabrik.md) (the pose is final), before `PhysicsStep` (which integrates the kinematic moves) and `BodySync`. Needs `AgentFactory` to have built the `HumanBot`. Scenes: templates `ik_world` (`ik_check`, `ik_check_terrain`, `ik_walk_slope`, `ik_walk_terrain`) and `ik_demo_world` (`walker_demo_gait`, `walker_demo_terrain`, `walker_demo_terrain_view`).

## Tests

Indirectly by every walk in `tests/unit/ik_gait.cpp` (GAIT.*, the checks are on the bodies), notably GAIT.8 (no jumps of joint speed between ticks) and GAIT.9 (the observation lane on the kinematic walk); IK.5 checks `RigModel::forward` of the rest and spawn poses. `tests/unit/terrain_walker.cpp` TW.9, TW.10.
