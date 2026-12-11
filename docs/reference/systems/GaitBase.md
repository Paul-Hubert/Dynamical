---
title: "GaitBase"
kind: system
generated: tools/gen_reference.py
class: "GaitBaseSys"
scope: "World"
---
# GaitBase
The kinematic walk's clock and base animation: follows the GaitCommand at the allowed rates, slows on slopes, advances the stride phase and the reference point, and writes pelvis, trunk, head and arms into the RigPose (legs are left to the IK).
| | |
|---|---|
| Kind | system |
| Class | `GaitBaseSys` |
| Scope | World |
| Needs renderer | no |
| Sources | [`src/logic/agents/gait.h:287`](../../../src/logic/agents/gait.h#L287), [`src/logic/agents/gait.cpp:319`](../../../src/logic/agents/gait.cpp#L319), [`src/logic/agents/gait.cpp:100`](../../../src/logic/agents/gait.cpp#L100) |

## Functionality

`gaitRig` (gait.cpp:100) gets the rig entity through `ensureRig` and get-or-emplaces `GaitCommand`, `GaitParams` and `GaitState` on it.

**Start.** On the first tick it computes the foot geometries (`footGeometry`: the foot segments' boxes as soles, hip/knee/ankle joints), the leg length (hip to sole), the reach (`leg_extension` x thigh + shank), the fold (shortest hip-ankle distance at the knee's flexion stop), the hip pivot in the pelvis frame; heading = command heading; the reference point `centre` on the ground under `command.start`; the phase in the middle of a double support; `pose.teleport`.

**Command following.** Steepness = max of the slope under the feet and the height change 0.4 and 0.8 m (`look_ahead`) ahead. Wanted speed = command speed x max(exp(-slope_slowdown x steepness), slope_speed_floor), capped so a step climbs at most `step_rise`; 0 below `min_speed`. Speed approaches it at `acceleration` / `braking`; heading turns toward the command at `turn_rate`.

**Gait laws.** Step length / leg = `step_factor (v / sqrt(g leg))^step_exponent`, stride time capped by `max_stride_time`, stance share by speed (0.55-0.72), amplitude = step length relative to the reference speed's; omega = sqrt(g / CoM height) (from BalanceState when valid); capture offset = step length / (e^(omega T_step) - 1). The phase advances unless the walker is stopped with both feet down side by side. The centre moves along the heading and stays on the ground.

**Slope.** Pitch and roll along/across the heading are low-passed (0.3 s) from the two prints' normals; the trunk lean follows speed and slope. With `scramble`, `low` rises smoothly between `scramble_from` and `scramble_full` of slope; `uphill` is the up-slope direction.

**Pose.** Pelvis yaw and list oscillate with the stride; the CoM target sways toward the stance foot (inverted pendulum); the hips bob at double support and drop by `scramble_crouch` x low; `hip_centre` and `com_target` (moved up the slope when scrambling by `forward`) are set. The pelvis root pose, the two spine joints (counter-rotation, lean) and the head (level gaze) are written; when scrambling, the tilt of the trunk toward the slope is searched (bisection on the shoulder height over the ground, with the pose moved by the last BalanceState offset) until the shoulders are `scramble_shoulder` from the ground, the spine bending up to `scramble_spine` per joint and the pelvis tipping for the rest; `forward` grows when even full tilt is not enough. Arms swing against the legs (`arm_swing`, `elbow`), hanging under a tilted trunk; hands at rest. Every joint written is clamped to the RigModel limits.

## Lifecycle

### `tick`

Advances GaitState and writes the RigPose's root, spine, head and arm joints.

## Expected behaviour

- The walker reaches the commanded speed at `acceleration` m/s2 on level ground.
- The phase stops only when standing with both feet together.
- Legs are not touched here (GaitFootIK + Fabrik).

## Ordering

First of the gait lane (after `GaitRoutes` in `ik_demo_world`): GaitBase, GaitFootIK, GaitHandIK, GaitBalance, Fabrik, RigPoseApply, PhysicsStep, BodySync, GaitChecks. Needs AgentFactory (HumanBot) and the ground field. Templates `ik_world`, `ik_demo_world`: ik_check, ik_check_terrain, ik_walk_slope, ik_walk_terrain (template `ik_world`); walker_demo_gait, walker_demo_terrain, walker_demo_terrain_view (template `ik_demo_world`).

## Components (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`HumanBotSpawn`](../components/HumanBotSpawn.md) | **R** (read) | view | ensureRig: the rig entity |
| [`Rig`](../components/Rig.md) | **RW** (readwrite) | get, all_of, emplace | the RigModel (ensureRig emplaces it on first use) |
| [`RigPose`](../components/RigPose.md) | **RW** (readwrite) | get, emplace_or_replace | root pose, spine, head, arms; `teleport` at the start |
| [`GaitCommand`](../components/GaitCommand.md) | **R** (read) | get_or_emplace | speed, heading, start (emplaced with defaults when the scene has none) |
| [`GaitParams`](../components/GaitParams.md) | **R** (read) | get_or_emplace | the gait's laws |
| [`GaitState`](../components/GaitState.md) | **RW** (readwrite) | get_or_emplace | clock, phase, speed, heading, centre, laws, slope, scramble state |
| [`BalanceState`](../components/BalanceState.md) | **R** (read) | try_get | last tick's CoM height and pelvis offset |

## Context variables (read / write)

| Type | Access | Operations | Notes |
|---|---|---|---|
| [`HumanBot`](../components/HumanBot.md) | **R** (read) | find | ensureRig: the body |
| [`GroundField`](../components/GroundField.md) | **RW** (readwrite) | find, emplace | `groundField(reg)`: the world's `std::shared_ptr<GroundField>`, a level PlaneField emplaced when none exists; queried with `below` / `height` (TerrainField caches meshed blocks) |

## Side effects

- Throws AssetError when the body has no UpLeg/Leg/Foot joints or a foot without a box.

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

- GAIT.* tests/unit/ik_gait.cpp
- TW.* tests/unit/terrain_walker.cpp

## See also

- [docs/physical-agents/ik-gait.md](../../../docs/physical-agents/ik-gait.md)

