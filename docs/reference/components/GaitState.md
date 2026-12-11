---
title: "GaitState"
kind: component
generated: tools/gen_reference.py
header: "src/logic/agents/gait.h:181"
registered_as: ""
---
# GaitState

The kinematic walk's running state: clock, phase, followed speed and heading, reference point, this tick's gait laws, slope, both feet (FootState) and hands (HandState), scrambling.

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/agents/gait.h:181`](../../../src/logic/agents/gait.h#L181) |

## Description

Nested: `FootState` (geometry `FootGeometry`: foot segment, hip/knee/ankle, sole frame and size, toe-out, pole, side; chain and target entities; stance, `FootContact` None/Heel/Flat/Toe, `current` and `next` `Footprint` (sole centre, frame, gap), planned/toe_latched/landed, rocker angles, pitch, relief, reach_relief, extra, lift, from pose, this tick's pose and pole), `HandState` (`HandGeometry` palm + shoulder/elbow/wrist + reach + pole_rest; chain, target; `HandContact` Free/Reaching/Planted/Releasing; current/next prints, from pose, t, grip, planted_now, held, wait, deficit, pose, pole). `footPhase(i)`, `direction()` and `right()` helpers.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `started, feet_ready` | `bool` | false | GaitBase started; GaitFootIK made the legs |
| `time` | `double` | 0 | s since the start |
| `phase` | `float` | 0 | of the stride, 0 at the left heel strike |
| `speed, heading` | `float` | 0 | followed command (m/s, rad) |
| `wanted_speed` | `float` | 0 | what speed approaches |
| `moving` | `bool` | false |  |
| `centre` | `glm::vec3` | 0 | reference point on the ground |
| `ground_version` | `uint64_t` | 0 | GroundField version the prints were fitted on |
| `leg_length, reach, fold` | `float` | 0.96, 0.84, 0.36 | hip to sole; longest and shortest hip-ankle distance, m |
| `step_length, stride_time, stance_share, amplitude` | `float` | 0, 1, 0.62, 0 | this tick's laws |
| `omega` | `float` | 3.1 | sqrt(g / CoM height) |
| `capture_offset` | `float` | 0 | m the heel lands behind the extrapolated CoM |
| `sway` | `float` | 0 | m lateral CoM target offset |
| `slope_pitch, slope_roll` | `float` | 0 | rad along / across the heading |
| `steepness` | `float` | 0 | tan of the steepest slope under / ahead |
| `lean` | `float` | 0 | rad trunk lean |
| `hip_centre` | `glm::vec3` | 0 | between the hip joints, before GaitBalance |
| `pivot` | `glm::vec3` | 0 | the same point in the pelvis frame |
| `com_target` | `glm::vec2` | 0 | x, z |
| `foot` | `std::array<FootState, 2>` |  | left, right |
| `hands_ready` | `bool` | false |  |
| `hand` | `std::array<HandState, 2>` |  | left, right |
| `low` | `float` | 0 | 0 upright, 1 lowest (scrambling) |
| `tilt` | `glm::vec2` | 0 | rad of pelvis + trunk toward the slope (along, right) |
| `forward` | `float` | 0 | m the CoM target moves up the slope at low = 1 |
| `shoulder_gap` | `float` | 0 | m shoulders to ground |
| `uphill` | `glm::vec3` | 0 | horizontal unit vector up the slope |
| `trunk_reach` | `glm::vec3` | 0 | trunk lean for the hands, world rotation vector |

## Lifecycle

get_or_emplace by the gait systems; replaced by a fresh one (old chains/targets destroyed) by GaitRoutes at each route.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [GaitChecks](../systems/GaitChecks.md), [GaitView](../systems/GaitView.md) |
| **RW** readwrite | [GaitBalance](../systems/GaitBalance.md), [GaitBase](../systems/GaitBase.md), [GaitFootIK](../systems/GaitFootIK.md), [GaitHandIK](../systems/GaitHandIK.md), [GaitRoutes](../systems/GaitRoutes.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [GaitBalance](../systems/GaitBalance.md) | system | World | **RW** | get_or_emplace | reads laws, feet, hands; writes `trunk_reach`, hand `deficit` / contact on release |
| [GaitBase](../systems/GaitBase.md) | system | World | **RW** | get_or_emplace | clock, phase, speed, heading, centre, laws, slope, scramble state |
| [GaitChecks](../systems/GaitChecks.md) | system | World | **R** | get_or_emplace | feet, hands, time, low, ground_version |
| [GaitFootIK](../systems/GaitFootIK.md) | system | World | **RW** | get_or_emplace | `foot[]` (FootState), `feet_ready`, `ground_version` |
| [GaitHandIK](../systems/GaitHandIK.md) | system | World | **RW** | get_or_emplace | `hand[]` (HandState), `hands_ready` |
| [GaitRoutes](../systems/GaitRoutes.md) | system | World | **RW** | try_get, emplace_or_replace | old chains/targets destroyed, then reset |
| [GaitView](../systems/GaitView.md) | system | Host | **R** | view, get | World: started, centre, heading, feet/hands state, prints, contacts, gait read-outs. |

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
| [`src/view/gait_view.cpp:93`](../../../src/view/gait_view.cpp#L93) | **R** | draws prints, targets and the CoM |

