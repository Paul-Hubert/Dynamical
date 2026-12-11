---
title: "IKChain"
kind: component
generated: tools/gen_reference.py
header: "src/logic/agents/ik.h:33"
registered_as: ""
---
# IKChain

A chain of a rig's joints from root to tip, solved by Fabrik whenever it has enabled IKTargets; also carries the last solve's results.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/agents/ik.h:33`](../../../src/logic/agents/ik.h#L33) |

## Description

One entity per chain. Its points are the joints' anchors: the target position is for the last joint's anchor, the target rotation for the last joint's child segment (leg: hip, knee, ankle; the foot is the tip segment).

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `rig` | `entt::entity` | null | the entity with Rig and RigPose |
| `name` | `std::string` | "" | e.g. 'left leg', 'right arm' |
| `joints` | `std::vector<int>` | {} | joint indices, root to tip |
| `pole_rest` | `glm::vec3` | 0 | where the inner joints point at the rest pose (zero: no pole) |
| `limits` | `bool` | true | clamp to the RigModel's limits |
| `yield` | `bool` | false | ... unless the tip then misses by more than 0.5 mm / 0.2 deg: the limits give way |
| `solved` | `bool` | false | result: solved this tick |
| `iterations` | `int` | 0 | result: FABRIK iterations |
| `position_error` | `float` | 0 | result: m between tip anchor and target |
| `rotation_error` | `float` | 0 | result: radians between tip segment and target |
| `limit_excess` | `float` | 0 | result: radians the limits took away (or would have), worst joint |
| `yielded` | `bool` | false | result: the limits gave way |

## Lifecycle

Created by GaitFootIK (legs) and GaitHandIK (arms) on their first tick; destroyed by GaitRoutes at each new route (recreated next tick).

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [GaitBalance](../systems/GaitBalance.md), [GaitChecks](../systems/GaitChecks.md) |
| **W** write | [GaitRoutes](../systems/GaitRoutes.md) |
| **RW** readwrite | [Fabrik](../systems/Fabrik.md), [GaitFootIK](../systems/GaitFootIK.md), [GaitHandIK](../systems/GaitHandIK.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Fabrik](../systems/Fabrik.md) | system | World | **RW** | view | joints, pole, limits, yield read; result fields written |
| [GaitBalance](../systems/GaitBalance.md) | system | World | **R** | get | joints, pole, limits, yield |
| [GaitChecks](../systems/GaitChecks.md) | system | World | **R** | get | residuals, limit excess, yielded |
| [GaitFootIK](../systems/GaitFootIK.md) | system | World | **RW** | create_entity, emplace, get | leg chains created once; `yield` set every tick |
| [GaitHandIK](../systems/GaitHandIK.md) | system | World | **RW** | create_entity, emplace, get | arm chains; `yield` set |
| [GaitRoutes](../systems/GaitRoutes.md) | system | World | **W** | destroy_entity | the old leg chain entities |

## Side effects of those systems

### [Fabrik](../systems/Fabrik.md)

_None._

### [GaitBalance](../systems/GaitBalance.md)

_None._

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

