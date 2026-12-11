---
title: "GaitCommand"
kind: component
generated: tools/gen_reference.py
header: "src/logic/agents/gait.h:25"
registered_as: "GaitCommand"
---
# GaitCommand

What the kinematic walker is asked to do: speed, heading and starting point.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/agents/gait.h:25`](../../../src/logic/agents/gait.h#L25) |
| Scene name | `GaitCommand` |

## Description

Scene JSON `{ speed, heading (degrees), start: [x, z] }`, speed >= 0. Heading 0 walks toward -z.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `speed` | `float` | 1.36 | m/s, horizontal |
| `heading` | `float` | 0 | radians about +y (JSON degrees) |
| `start` | `glm::vec2` | 0 | x, z where it stands at the first tick |

## Lifecycle

From the scene or get_or_emplace by the gait systems; GaitRoutes rewrites `start` and `heading` at each route.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [GaitBalance](../systems/GaitBalance.md), [GaitBase](../systems/GaitBase.md), [GaitChecks](../systems/GaitChecks.md), [GaitFootIK](../systems/GaitFootIK.md), [GaitHandIK](../systems/GaitHandIK.md) |
| **RW** readwrite | [GaitRoutes](../systems/GaitRoutes.md), [GaitView](../systems/GaitView.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [GaitBalance](../systems/GaitBalance.md) | system | World | **R** | get_or_emplace | (through gaitRig) |
| [GaitBase](../systems/GaitBase.md) | system | World | **R** | get_or_emplace | speed, heading, start (emplaced with defaults when the scene has none) |
| [GaitChecks](../systems/GaitChecks.md) | system | World | **R** | get_or_emplace | (through gaitRig) |
| [GaitFootIK](../systems/GaitFootIK.md) | system | World | **R** | get_or_emplace | heading for landing planning |
| [GaitHandIK](../systems/GaitHandIK.md) | system | World | **R** | get_or_emplace |  |
| [GaitRoutes](../systems/GaitRoutes.md) | system | World | **RW** | get_or_emplace | reads speed; writes start and heading |
| [GaitView](../systems/GaitView.md) | system | Host | **RW** | view, get | World: `speed`, `heading` edited from the panel. |

## Side effects of those systems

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

### [GaitView](../systems/GaitView.md)

- Creates and reuses host marker entities (destroyed at finish).
- ImGui window `Gait`.

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/view/gait_view.cpp:94`](../../../src/view/gait_view.cpp#L94) | **R** | gait debug view |

