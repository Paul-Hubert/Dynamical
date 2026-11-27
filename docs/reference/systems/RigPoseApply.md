# RigPoseApply

| | |
|---|---|
| Class | `dy::RigPoseApplySys` (`src/logic/agents/ik.h`, `src/logic/agents/ik.cpp`) |
| Registered | `src/logic/agents/ik.cpp` — scope World, needs renderer no |
| Params | none |
| Runs | world fixed lane, every tick, after `Fabrik`, before `PhysicsStep` |

## Purpose

Puts the kinematic ragdoll of the world's `HumanBot` in the pose of its `RigPose`.

## Behaviour

Returns when there is no built `HumanBot`. When the walker is not kinematic it logs `RigPoseApply: the HumanBot is not
kinematic` once per process and returns. For each entity with `Rig` and `RigPose`: forward kinematics of the pose (pelvis
pose, then each joint's child from its parent, the anchor shared) gives every segment's world pose; each body is moved with
`MoveKinematic` over `h` (Jolt gives it the velocity that reaches the pose in one step), or set with
`SetPositionAndRotation` when `RigPose::teleport` is set or `h <= 0`. `teleport` is then cleared.

## Components and context variables

| Name | Kind | Access | How |
|---|---|---|---|
| `HumanBot` | context | R | find |
| `Rig` | component | R | view |
| `RigPose` | component | RW | view; teleport cleared |
| `PhysicsWorld` | context | RW | MoveKinematic, SetPositionAndRotation |

## Side effects

Moves the 16 Jolt bodies of the ragdoll. One error log per process on a dynamic walker.

## Interactions

After `Fabrik`; `PhysicsStep` then moves the bodies, `BodySync` reads them back, `GaitChecks` measures them. `GaitBase` sets
`teleport` on its first tick.

## Tests and scenes

`tests/unit/ik_gait.cpp` (GAIT.*), `tests/unit/terrain_walker.cpp` (TW.7, TW.9, TW.10); scenes `ik_walk_slope`,
`ik_walk_terrain`, `ik_check`, `walker_demo_gait`.
