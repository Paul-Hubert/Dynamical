---
title: "BalanceState"
kind: component
generated: tools/gen_reference.py
header: "src/logic/agents/gait.h:223"
registered_as: ""
---
# BalanceState

GaitBalance's results: the solved pose's centre of mass, its velocity and extrapolation, the hips' crouch / lift / offset, the support polygon and capture metrics.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/agents/gait.h:223`](../../../src/logic/agents/gait.h#L223) |

## Description

On the rig entity; read on the next tick by GaitBase (CoM height, offset), GaitFootIK and GaitHandIK (offset, lead), and by GaitChecks.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `valid` | `bool` | false |  |
| `com, velocity` | `glm::vec3` | 0 | m, m/s (velocity low-passed) |
| `xcom` | `glm::vec3` | 0 | extrapolated CoM on the ground: com + v / omega |
| `ground` | `float` | 0 | ground height under the CoM |
| `lead` | `float` | 0 | m xcom is ahead of the reference point |
| `error` | `float` | 0 | m between the CoM and its target |
| `iterations` | `int` | 0 |  |
| `crouch` | `float` | 0 | m the hips sit under nominal |
| `bias` | `float` | 0 | m of crouch held through the stride |
| `deficit, wanted` | `float` | 0 | most reach lacked this step; what bias settles to |
| `lift` | `float` | 0 | m the hips are held up for the knees (scrambling) |
| `lift_room, lift_room_step` | `float` | 10 | least reach left over the hips last step / this step |
| `offset` | `glm::vec3` | 0 | where the hips ended from where GaitBase put them |
| `support` | `std::vector<glm::vec2>` | {} | convex hull (x, z) of the prints and planted palms |
| `outside` | `float` | 0 | m the CoM is outside it |
| `lateral_margin` | `float` | 0 | m from xcom to the stance foot's outer edge |
| `captured` | `bool` | false | a heel struck this tick |
| `capture_error` | `float` | 0 | m along the heading between the heel and xcom - capture_offset |

## Lifecycle

get_or_emplace by GaitBalance; removed by GaitRoutes at each route.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [GaitBase](../systems/GaitBase.md), [GaitChecks](../systems/GaitChecks.md), [GaitFootIK](../systems/GaitFootIK.md), [GaitHandIK](../systems/GaitHandIK.md), [GaitView](../systems/GaitView.md) |
| **W** write | [GaitRoutes](../systems/GaitRoutes.md) |
| **RW** readwrite | [GaitBalance](../systems/GaitBalance.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [GaitBalance](../systems/GaitBalance.md) | system | World | **RW** | get_or_emplace | all fields |
| [GaitBase](../systems/GaitBase.md) | system | World | **R** | try_get | last tick's CoM height and pelvis offset |
| [GaitChecks](../systems/GaitChecks.md) | system | World | **R** | try_get | capture, CoM error, outside, margins, offset |
| [GaitFootIK](../systems/GaitFootIK.md) | system | World | **R** | try_get | last pelvis offset, `lead` of the extrapolated CoM |
| [GaitHandIK](../systems/GaitHandIK.md) | system | World | **R** | try_get | last pelvis offset |
| [GaitRoutes](../systems/GaitRoutes.md) | system | World | **W** | remove | dropped at each route start |
| [GaitView](../systems/GaitView.md) | system | Host | **R** | try_get | World: com, xcom, ground, support polygon, balance read-outs. |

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
| [`src/view/gait_view.cpp:95`](../../../src/view/gait_view.cpp#L95) | **R** | gait debug view |

