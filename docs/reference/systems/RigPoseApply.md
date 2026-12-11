---
title: "RigPoseApply"
kind: system
generated: tools/gen_reference.py
class: "RigPoseApplySys"
scope: "World"
---
# RigPoseApply
Forward kinematics of every RigPose onto the kinematic HumanBot's Jolt bodies (MoveKinematic, or a teleport the first time).
| | |
|---|---|
| Kind | system |
| Class | `RigPoseApplySys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/agents/ik.h:95`](../../../src/logic/agents/ik.h#L95), [`src/logic/agents/ik.cpp:284`](../../../src/logic/agents/ik.cpp#L284) |

## Functionality

For a built HumanBot (a dynamic one logs one error and is left alone): for every entity with `Rig` and `RigPose`, `RigModel::forward` gives the world pose of each segment, applied to the matching Jolt body with `MoveKinematic` over h, or `SetPositionAndRotation` when `pose.teleport` (set at the gait's start and by `RigPose` defaults) or h <= 0. `teleport` is then cleared.

## Lifecycle

### `tick`

Moves the kinematic bodies to the rig pose.

## Expected behaviour

- Only acts on a kinematic HumanBot.
- After it, PhysicsStep gives the bodies the velocity of the pose change.

## Ordering

After `Fabrik`, before `PhysicsStep`. Templates `ik_world`, `ik_demo_world`: ik_check, ik_check_terrain, ik_walk_slope, ik_walk_terrain (template `ik_world`); walker_demo_gait, walker_demo_terrain, walker_demo_terrain_view (template `ik_demo_world`).

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`Rig`](../components/Rig.md) | **R** (read) | view | the model |
| [`RigPose`](../components/RigPose.md) | **RW** (readwrite) | view | read; `teleport` cleared |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`HumanBot`](../components/HumanBot.md) | **R** (read) | find | body ids, kinematic |
| [`PhysicsWorld`](../components/PhysicsWorld.md) | **RW** (readwrite) | find, emplace | MoveKinematic / SetPositionAndRotation |

## Side effects

- Moves Jolt bodies.
- Logs an error once per process when the bot is dynamic (static flag).

## Scenes

| Scene | Lane |
|---|---|
| `ik_check` | world |
| `ik_check_terrain` | world |
| `ik_walk_slope` | world |
| `ik_walk_terrain` | world |
| `walker_demo_gait` | world |
| `walker_demo_terrain` | world |
| `walker_demo_terrain_view` | world |

## Tests

- IK.*, GAIT.* tests/unit/ik_gait.cpp

## See also

- [docs/physical-agents/ik-gait.md](../../../docs/physical-agents/ik-gait.md)

