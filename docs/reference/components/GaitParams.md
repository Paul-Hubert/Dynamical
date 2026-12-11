---
title: "GaitParams"
kind: component
generated: tools/gen_reference.py
header: "src/logic/agents/gait.h:32"
registered_as: "GaitParams"
---
# GaitParams

The kinematic walk's laws and shapes (stride, rockers, swing, pelvis, command following, slopes, balance, scrambling).

| | |
|---|---|
| Kind | component |
| Header | [`src/logic/agents/gait.h:32`](../../../src/logic/agents/gait.h#L32) |
| Scene name | `GaitParams` |

## Description

On the rig entity. Angles in radians, lengths in metres; the scene JSON (gait.cpp:1537) gives angles in degrees and only accepts the fields not marked 'not in JSON'. Emplaced with defaults by `gaitRig` when the scene has none.

## Fields

| Field | Type | Default | Description |
|---|---|---|---|
| `step_factor` | `float` | 1.11 | step length / leg length = step_factor * Froude^step_exponent |
| `step_exponent` | `float` | 0.42 |  |
| `max_stride_time` | `float` | 1.6 | s; slow walking shortens the step instead |
| `stance_share` | `float` | 0.62 | share of the stride a foot is down at reference_speed |
| `stance_share_rate` | `float` | -0.055 | per m/s (not in JSON) |
| `reference_speed` | `float` | 1.36 | m/s (not in JSON) |
| `step_width` | `float` | 0.14 | m between the sole centres' paths |
| `flat_start` | `float` | 0.16 | share of stance: heel rocker until here (not in JSON) |
| `heel_off` | `float` | 0.5 | share of stance: flat until here, then toe rocker (not in JSON) |
| `strike_angle` | `float` | 0.26 | rad (JSON degrees) sole pitch at heel strike at reference_speed |
| `toe_angle` | `float` | 1.05 | rad (JSON degrees) sole pitch at toe-off |
| `swing_lift` | `float` | 0.03 | m extra ankle arc |
| `swing_clearance` | `float` | 0.025 | m least gap between sole and ground in swing |
| `swing_level` | `float` | 0.6 | share of the swing by which the sole reaches its landing pitch (not in JSON) |
| `replan_until` | `float` | 0.6 | share of the swing during which the landing is replanned (not in JSON) |
| `max_heel_rise` | `float` | 1.4 | rad (not in JSON) |
| `heel_drop_rate` | `float` | 2.5 | rad/s (not in JSON) |
| `ankle_margin` | `float` | 0.035 | rad from the dorsiflexion stop where the heel rises (not in JSON) |
| `knee_follow` | `float` | 0.5 | in a turn the knee points this share from the pelvis' forward to the foot's (not in JSON) |
| `knee_out` | `float` | 0.5 | the knee points this share from the walker's forward to the toes |
| `ankle_roll_extra` | `float` | 0 | rad (JSON degrees) added to the ankles' IK swing limit about the foot's long axis |
| `ankle_yaw_extra` | `float` | 0 | rad (JSON degrees) ... about the sole's normal |
| `yield_limits` | `bool` | true | a planted foot comes first: the IK limits give way |
| `leg_extension` | `float` | 0.992 | most of thigh + shank a leg stretches to |
| `hip_height` | `float` | 1 | hips over the ankles in mid stance, share of the reach |
| `bob` | `float` | 0.035 | m the hips sink at double support (not in JSON) |
| `crouch_time` | `float` | 0.35 | s for the hips to settle to the crouch (not in JSON) |
| `pelvis_yaw, pelvis_list` | `float` | 0.07, 0.035 | rad amplitudes at reference_speed (not in JSON) |
| `counter_rotation` | `float` | 0.6 | shoulders against the pelvis yaw (not in JSON) |
| `lean` | `float` | 0.035 | rad trunk pitch at reference_speed (not in JSON) |
| `lean_slope_gain` | `float` | 0.5 | trunk pitch per radian of slope along the heading |
| `arm_swing, arm_bias, elbow, elbow_swing` | `float` | 0.32, 0.05, 0.17, 0.2 | rad (not in JSON) |
| `acceleration` | `float` | 1 | m/s2 speeding up |
| `turn_rate` | `float` | 0.7 | rad/s |
| `min_speed` | `float` | 0.05 | m/s under which the walker stands (not in JSON) |
| `slope_slowdown` | `float` | 1.5 | speed = command * exp(-slope_slowdown \|tan slope\|) |
| `slope_speed_floor` | `float` | 0.25 | ... no less than this share |
| `step_rise` | `float` | 0.35 | m a step climbs or drops at most (0: no cap) |
| `look_ahead` | `float` | 0.8 | m ahead where a steeper slope already slows (not in JSON) |
| `braking` | `float` | 2.5 | m/s2 slowing down (not in JSON) |
| `max_print_rise` | `float` | 0.5 | m between a landing and the other print (not in JSON) |
| `max_print_tilt` | `float` | 1.31 | rad steepest stood-on ground (not in JSON) |
| `balance_iterations` | `int` | 8 | (not in JSON) |
| `balance_tolerance` | `float` | 3e-4 | m (not in JSON) |
| `velocity_smoothing` | `float` | 0.08 | s CoM velocity filter (not in JSON) |
| `scramble` | `bool` | false | trunk down and hands on the ground on steep slopes |
| `scramble_from, scramble_full` | `float` | 0.35, 0.87 | rad (JSON degrees) of slope over which the trunk comes down |
| `scramble_crouch` | `float` | 0.15 | hips lowered by this share of the reach at full scramble |
| `scramble_shoulder` | `float` | 0.3 | m shoulders-to-ground the trunk tilts for |
| `scramble_lean` | `float` | 1.5 | rad (JSON degrees) most tilt |
| `scramble_past` | `float` | 0.5 | rad past lying along the slope (not in JSON) |
| `scramble_forward` | `float` | 0.45 | m the CoM target moves up the slope at most (not in JSON) |
| `scramble_spine` | `float` | 0.42 | rad each spine joint bends (not in JSON) |
| `hand_plant_reach, hand_reach` | `float` | 0.86, 0.97 | shares of the arm for taking / keeping a hold (not in JSON) |
| `hand_behind` | `float` | 0.12 | m behind the shoulder before moving on (not in JSON) |
| `hand_over` | `float` | 0.35 | rad outside limits before moving on (not in JSON) |
| `hand_hold` | `float` | 0.4 | s held before moving on (not in JSON) |
| `hand_time` | `float` | 0.3 | s to reach a hold or go back |
| `hand_lift` | `float` | 0.05 | m off the ground on the way (not in JSON) |
| `hand_max_tilt` | `float` | 1.48 | rad (not in JSON) |
| `trunk_reach` | `float` | 0.35 | rad (JSON degrees) the trunk leans further for a planted hand |
| `trunk_return` | `float` | 0.4 | s for that lean to go (not in JSON) |
| `hand_support` | `float` | 0.1 | CoM target moves this share toward each planted palm |

## Lifecycle

From the scene (`ik_world`: `{scramble}`, `ik_demo_world`: `{slope_slowdown: 0, step_rise: 0, yield_limits: false}`) or get_or_emplace by the gait systems; read only by them.

## Systems that touch it

| | Systems |
|---|---|
| **R** read | [GaitBalance](../systems/GaitBalance.md), [GaitBase](../systems/GaitBase.md), [GaitChecks](../systems/GaitChecks.md), [GaitFootIK](../systems/GaitFootIK.md), [GaitHandIK](../systems/GaitHandIK.md) |
| **RW** readwrite | [GaitView](../systems/GaitView.md) |

| System | Kind | Scope | Access | Operations | What it does with it |
|---|---|---|---|---|---|
| [GaitBalance](../systems/GaitBalance.md) | system | World | **R** | get_or_emplace | balance, crouch, hand and trunk parameters |
| [GaitBase](../systems/GaitBase.md) | system | World | **R** | get_or_emplace | the gait's laws |
| [GaitChecks](../systems/GaitChecks.md) | system | World | **R** | get_or_emplace | (through gaitRig) |
| [GaitFootIK](../systems/GaitFootIK.md) | system | World | **R** | get_or_emplace |  |
| [GaitHandIK](../systems/GaitHandIK.md) | system | World | **R** | get_or_emplace | scramble and hand_* parameters |
| [GaitView](../systems/GaitView.md) | system | Host | **RW** | try_get | World: strike/toe angles, step width, slope slowdown, lean gain, yield_limits, scramble parameters edited. |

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

### [GaitView](../systems/GaitView.md)

- Creates and reuses host marker entities (destroyed at finish).
- ImGui window `Gait`.

## Other code that touches it

| Where | Access | Notes |
|---|---|---|
| [`src/view/gait_view.cpp:97`](../../../src/view/gait_view.cpp#L97) | **R** | gait debug view |

