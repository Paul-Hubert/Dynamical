---
title: "RigPose"
kind: component
generated: tools/gen_reference.py
header: "src/logic/agents/rig_pose.h:19"
registered_as: ""
---
# RigPose

A rig's pose as joint angles: the pelvis segment's world pose and one rotation per joint in its constraint frame (identity at rest).

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/agents/rig_pose.h:19`](../../../src/logic/agents/rig_pose.h#L19) |

## Description

Component of the rig entity (the one with HumanBotSpawn). GaitBase writes the root, trunk, head and arms, GaitBalance the root position and trunk lean, Fabrik the limbs; RigPoseApply turns it into body poses through `RigModel::forward`. Joint rotations are in the joint's constraint frame (X twist, Y plane, Z normal).

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `root_position` | `glm::vec3` | 0 | world position of the pelvis segment, m |
| `root_rotation` | `glm::quat` | identity | world rotation of the pelvis segment |
| `joint` | `std::vector<glm::quat>` | {} | one per joint of the body file |
| `teleport` | `bool` | true | the next RigPoseApply sets the bodies instead of moving them |

## Lifecycle

Emplaced (`RigModel::spawnPose()`) by `ensureRig` (rig_pose.cpp:159) on the first call of Fabrik, a gait system or GaitRoutes; lives with the entity.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [GaitChecks](../systems/GaitChecks.md), [GaitFootIK](../systems/GaitFootIK.md), [GaitHandIK](../systems/GaitHandIK.md) |
| **W** write | [GaitRoutes](../systems/GaitRoutes.md) |
| **RW** readwrite | [Fabrik](../systems/Fabrik.md), [GaitBalance](../systems/GaitBalance.md), [GaitBase](../systems/GaitBase.md), [RigPoseApply](../systems/RigPoseApply.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Fabrik](../systems/Fabrik.md) | system | World | **RW** | try_get, emplace_or_replace | joint angles written; emplaced (spawn pose) by ensureRig |
| [GaitBalance](../systems/GaitBalance.md) | system | World | **RW** | get | root position, spine joints (trunk lean) |
| [GaitBase](../systems/GaitBase.md) | system | World | **RW** | get, emplace_or_replace | root pose, spine, head, arms; `teleport` at the start |
| [GaitChecks](../systems/GaitChecks.md) | system | World | **R** | get | (through gaitRig) |
| [GaitFootIK](../systems/GaitFootIK.md) | system | World | **R** | get | copied for trial solves |
| [GaitHandIK](../systems/GaitHandIK.md) | system | World | **R** | get | copied for forward kinematics and trial solves |
| [GaitRoutes](../systems/GaitRoutes.md) | system | World | **W** | emplace_or_replace | ensureRig (spawn pose on first use) |
| [RigPoseApply](../systems/RigPoseApply.md) | system | World | **RW** | view | read; `teleport` cleared |

## Side effects of those systems

### [Fabrik](../systems/Fabrik.md)

_None._

### [GaitBalance](../systems/GaitBalance.md)

_None._

### [GaitBase](../systems/GaitBase.md)

- Throws AssetError when the body has no UpLeg/Leg/Foot joints or a foot without a box.

### [GaitChecks](../systems/GaitChecks.md)

_None._

### [GaitFootIK](../systems/GaitFootIK.md)

- Creates 2 chain and 2 target entities.
- Mutates the shared RigModel's ankle limits.

### [GaitHandIK](../systems/GaitHandIK.md)

- Creates 2 chain and 2 target entities on first use.
- Throws AssetError when the body has no Arm/ForeArm/Hand joints or a hand without a box.

### [GaitRoutes](../systems/GaitRoutes.md)

- Destroys and (through GaitFootIK next tick) recreates the leg IK entities at each route.
- Draws from WorldRng.
- Logs a warning when no route is found.

### [RigPoseApply](../systems/RigPoseApply.md)

- Moves Jolt bodies.
- Logs an error once per process when the bot is dynamic (static flag).

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/view/gait_view.cpp`](../../../src/view/gait_view.cpp) | **R** | gait debug view (through the rig entity) |

