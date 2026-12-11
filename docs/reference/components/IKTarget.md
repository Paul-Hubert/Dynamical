---
title: "IKTarget"
kind: component
generated: tools/gen_reference.py
header: "src/logic/agents/ik.h:52"
registered_as: ""
---
# IKTarget

What a system wants from an IKChain: a tip position, rotation and pole, with weight and priority.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/agents/ik.h:52`](../../../src/logic/agents/ik.h#L52) |

## Description

Any number per chain: among enabled ones with weight > 0 the highest priority wins, equal priorities blend by weight; a total weight under 1 blends the solution with the previous pose.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `chain` | `entt::entity` | null | the IKChain entity |
| `position` | `glm::vec3` | 0 | world position of the tip joint's anchor, m |
| `rotation` | `glm::quat` | identity | world rotation of the tip segment |
| `use_rotation` | `bool` | true |  |
| `pole` | `glm::vec3` | 0 | world direction for the inner joints; zero: the chain's rest pole carried by the root's parent |
| `weight` | `float` | 1 |  |
| `priority` | `int` | 0 |  |
| `enabled` | `bool` | true |  |
| `owner` | `std::string` | "" | the system that updates it ('GaitFootIK', 'GaitHandIK') |

## Lifecycle

Created with the chains by GaitFootIK / GaitHandIK; updated by them every tick; destroyed by GaitRoutes at each new route.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [Fabrik](../systems/Fabrik.md), [GaitBalance](../systems/GaitBalance.md), [GaitView](../systems/GaitView.md) |
| **W** write | [GaitFootIK](../systems/GaitFootIK.md), [GaitHandIK](../systems/GaitHandIK.md), [GaitRoutes](../systems/GaitRoutes.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [Fabrik](../systems/Fabrik.md) | system | World | **R** | view | goals per chain |
| [GaitBalance](../systems/GaitBalance.md) | system | World | **R** | get | leg and arm goals |
| [GaitFootIK](../systems/GaitFootIK.md) | system | World | **W** | create_entity, emplace, get | leg targets: position, rotation, pole, enabled |
| [GaitHandIK](../systems/GaitHandIK.md) | system | World | **W** | create_entity, emplace, get | arm targets |
| [GaitRoutes](../systems/GaitRoutes.md) | system | World | **W** | destroy_entity | the old leg target entities |
| [GaitView](../systems/GaitView.md) | system | Host | **R** | try_get | World: positions of the feet's and hands' targets (`enabled`). |

## Side effects of those systems

### [Fabrik](../systems/Fabrik.md)

_None._

### [GaitBalance](../systems/GaitBalance.md)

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

### [GaitView](../systems/GaitView.md)

- Creates and reuses host marker entities (destroyed at finish).
- ImGui window `Gait`.

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/view/gait_view.cpp:188`](../../../src/view/gait_view.cpp#L188) | **R** | draws the targets |

