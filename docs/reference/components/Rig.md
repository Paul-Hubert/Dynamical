---
title: "Rig"
kind: component
generated: tools/gen_reference.py
header: "src/logic/agents/rig_pose.h:100"
registered_as: ""
---
# Rig

The rig of a world: a shared RigModel (the body file's kinematic tree without Jolt) on the entity with HumanBotSpawn.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/agents/rig_pose.h:100`](../../../src/logic/agents/rig_pose.h#L100) |

## Description

`RigModel` (rig_pose.h:47): segments, joints, joint order parents first, constraint frames in parent/child, rest frames, anchors in parent/child frames, IK `limits` (may be enlarged: GaitFootIK widens the ankles) and the body file's `body_limits`, mass fractions; forward kinematics, joint/child rotation conversions, `clamp` / `excess` against swing-twist limits, centre of mass.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `model` | `std::shared_ptr<RigModel>` | null | the rig's kinematic model; mutable (limits) |

## Lifecycle

Emplaced by `ensureRig` with a RigModel of the HumanBot's body; never removed.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [RigPoseApply](../systems/RigPoseApply.md) |
| **W** write | [GaitRoutes](../systems/GaitRoutes.md) |
| **RW** readwrite | [Fabrik](../systems/Fabrik.md), [GaitBalance](../systems/GaitBalance.md), [GaitBase](../systems/GaitBase.md), [GaitChecks](../systems/GaitChecks.md), [GaitFootIK](../systems/GaitFootIK.md), [GaitHandIK](../systems/GaitHandIK.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Fabrik](../systems/Fabrik.md) | system | World | **RW** | try_get, all_of, emplace | the RigModel; emplaced by ensureRig on the HumanBotSpawn entity |
| [GaitBalance](../systems/GaitBalance.md) | system | World | **RW** | get, all_of, emplace | the RigModel (ensureRig emplaces it on first use) |
| [GaitBase](../systems/GaitBase.md) | system | World | **RW** | get, all_of, emplace | the RigModel (ensureRig emplaces it on first use) |
| [GaitChecks](../systems/GaitChecks.md) | system | World | **RW** | get, all_of, emplace | the RigModel (ensureRig emplaces it on first use) |
| [GaitFootIK](../systems/GaitFootIK.md) | system | World | **RW** | get, all_of, emplace | the RigModel (ensureRig emplaces it on first use) |
| [GaitHandIK](../systems/GaitHandIK.md) | system | World | **RW** | get, all_of, emplace | the RigModel (ensureRig emplaces it on first use) |
| [GaitRoutes](../systems/GaitRoutes.md) | system | World | **W** | all_of, emplace | ensureRig |
| [RigPoseApply](../systems/RigPoseApply.md) | system | World | **R** | view | the model |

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

