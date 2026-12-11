---
title: "GaitReport"
kind: component
generated: tools/gen_reference.py
header: "src/logic/agents/gait.h:245"
registered_as: ""
---
# GaitReport

GaitChecks' measurements of the kinematic bodies: this tick's values and the worst since `settle` seconds (contact, penetration, slip, sole angle, limits, IK residuals, capture, hands).

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/agents/gait.h:245`](../../../src/logic/agents/gait.h#L245) |

## Description

Read by the tests (GAIT.*, TW.*), `ik_check` / `ik_check_terrain` and the gait view. All distances in m, angles in rad.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `settle` | `double` | 2 | s before maxima are kept |
| `ticks, steps` | `int` | 0 |  |
| `contact_error / max_contact_error` | `float` | 0 | planted sole point to ground |
| `penetration / max_penetration` | `float` | 0 | sole point under the ground |
| `slip / max_slip` | `float` | 0 | planted sole point moved since planted |
| `sole_angle / max_sole_angle` | `float` | 0 | flat sole vs its print |
| `limit_excess / max_limit_excess` | `float` | 0 | outside the IK limits |
| `body_limit_excess / max_body_limit_excess` | `float` | 0 | outside the body file's limits |
| `worst_joint` | `int` | -1 |  |
| `ik_position, ik_rotation (+ max_)` | `float` | 0 | stance legs' IK residuals |
| `swing_ik_position, swing_ik_rotation (+ max_)` | `float` | 0 | swing legs' IK residuals |
| `max_relief` | `float` | 0 | most heel rise an ankle stop asked |
| `ik_limit / max_ik_limit` | `float` | 0 | what the IK limits took away |
| `yielded` | `int` | 0 | ticks a leg's limits gave way since settle |
| `capture_error / max_capture_error` | `float` | 0 |  |
| `max_com_error, max_outside` | `float` | 0 |  |
| `min_lateral_margin` | `float` | 1 |  |
| `max_gap` | `float` | 0 | least flat ground a foot stood on |
| `mean_speed` | `float` | 0 | m/s of the CoM since settle |
| `planted, is_planted` | `std::array<std::array<glm::vec3\|bool, 4>, 2>` |  | where each sole corner was planted |
| `settle_com, settle_time` | `glm::vec3, double` | 0, -1 |  |
| `hand_contact_error, hand_penetration, hand_slip, hand_ik_position, hand_ik_rotation (+ max_)` | `float` | 0 | palms |
| `max_arm_limit` | `float` | 0 |  |
| `hand_ticks, hand_holds` | `std::array<int, 2>` | 0 | ticks planted, holds taken since settle |
| `max_low` | `float` | 0 |  |
| `min_hip_height` | `float` | 10 | m hips over the reference point |
| `hand_planted, hand_is_planted` | `std::array<std::array<glm::vec3\|bool, 4>, 2>` |  |  |

## Lifecycle

get_or_emplace by GaitChecks; its planted marks and settle time cleared by GaitRoutes at each route.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [GaitView](../systems/GaitView.md) |
| **RW** readwrite | [GaitChecks](../systems/GaitChecks.md), [GaitRoutes](../systems/GaitRoutes.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [GaitChecks](../systems/GaitChecks.md) | system | World | **RW** | get_or_emplace | all fields |
| [GaitRoutes](../systems/GaitRoutes.md) | system | World | **RW** | try_get | planted marks and settle time cleared |
| [GaitView](../systems/GaitView.md) | system | Host | **R** | try_get | World: error read-outs. |

## Side effects of those systems

### [GaitChecks](../systems/GaitChecks.md)

_None._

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
| [`src/view/gait_view.cpp:96`](../../../src/view/gait_view.cpp#L96) | **R** | gait debug view |

