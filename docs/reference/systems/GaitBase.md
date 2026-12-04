# GaitBase

`GaitBaseSys` · [`src/logic/agents/gait.cpp`](../../../src/logic/agents/gait.cpp) · scope World · renderer no · folder [src/logic/agents](../folders/src/logic/agents/README.md)

The clock and base animation of the kinematic walk (docs/physical-agents/ik-gait.md). It follows the `GaitCommand` at the rates the walker can manage, advances the stride phase and the walker's reference point on the ground, and writes the pelvis, spine, head and arms into the `RigPose`. It leaves the legs to `GaitFootIK` and `Fabrik`, and the final hip position to `GaitBalance`.

## Behaviour

Only `tick` does anything. Every tick starts with `gaitRig()`: `ensureRig()` finds the first entity with `HumanBotSpawn` and, once the `HumanBot` context variable has a body, puts a `Rig` (a `RigModel` of the body file) and a `RigPose` at the spawn pose on it. Then `GaitCommand`, `GaitParams` and `GaitState` are `get_or_emplace`d on that entity. With no `HumanBot`, no body, or no `HumanBotSpawn` entity, the tick returns.

**First tick (`GaitState::started` false)**
- Reads the sole of each foot from the body file (`footGeometry`: the foot segment's box, its most vertical axis as the normal, its longer horizontal axis as the toes, the joints `LeftUpLeg`/`LeftLeg`/`LeftFoot` and the right ones). Throws `AssetError` if a joint or the box is missing.
- `leg_length` = hip anchor height minus sole height at rest. `reach` = `leg_extension` × (thigh + shank). `fold` = the hip-to-ankle distance with the knee bent to its twist limit (at least 0.3 rad), used when scrambling.
- `pivot` = the midpoint of the two hip anchors in the pelvis frame.
- `heading` = the command's heading; `speed` = 0; `centre` = the command's `start` (x, z) dropped onto the ground field from y = 4096 (y = 0 when nothing is below).
- `phase` starts in the middle of a double support: 0.5 × (share − 0.5), where share is `stance_share` corrected to speed 0 and clamped to 0.55..0.72.
- Sets `RigPose::teleport` so that `RigPoseApply` places the bodies instead of moving them.

**Every tick**
1. **Command following.** Steepness = the larger of `hypot(tan slope_pitch, tan slope_roll)` (from the last tick) and the height change along the heading at 0.5 × and 1 × `look_ahead` divided by the distance. The wanted speed is `command.speed × max(exp(−slope_slowdown × steepness), slope_speed_floor)`; with `step_rise` > 0 it is also capped at `2 × step_rise / (max_stride_time × steepness)` (but not below 1.2 × `min_speed`), so that a step never climbs more than `step_rise`. It is 0 when the command is under `min_speed`. `speed` approaches it at `acceleration` (speeding up) or `braking` (slowing down). `heading` turns toward the command's heading at most `turn_rate` × dt. `moving` = command or speed over `min_speed`.
2. **Gait laws.** With leg = `leg_length` and v = max(speed, `min_speed`): step law L(v) = leg × `step_factor` × (v / √(g·leg))^`step_exponent`; `stride_time` = min(2·L(v)/v, `max_stride_time`); `step_length` = speed × stride_time / 2; `stance_share` = `stance_share + stance_share_rate × (speed − reference_speed)` clamped to 0.55..0.72; `amplitude` = step_length / L(reference_speed), clamped to 0..1.25. `omega` = √(g / centre-of-mass height), the height taken from `BalanceState` (com.y − ground) when valid, else 1.08 × leg, never under 0.3 m. `capture_offset` = step_length / (exp(omega × step time) − 1).
3. **Clock.** The phase advances by dt / stride_time while the walker moves, and also while it is not standing with both feet down side by side (within 6 cm along the heading): a walker that stops finishes the step that brings its feet together. `time` += dt.
4. **Reference point.** `centre` moves along the heading at `speed` and is put back on the ground (`GroundField::height` from 2 m above).
5. **Slope.** The ground normal is the mean of the two prints' normals once the feet are set, else the normal under the centre. `slope_pitch` (uphill along the heading) and `slope_roll` (right side up) follow it with a 0.3 s filter. The trunk `lean` = `lean` × min(speed / reference_speed, 1.5) + `lean_slope_gain` × slope_pitch, filtered the same way.
6. **Scrambling level.** With `GaitParams::scramble`, `low` goes toward smoothstep((slope − scramble_from) / (scramble_full − scramble_from)) with the same filter. When scramble is off and `low` has decayed under 1e-4, `low`, `tilt` and `forward` are zeroed. `uphill` = the horizontal unit vector up the slope (zero on level ground).
7. **Pelvis and centre of mass target.** With φ = 2π·phase: pelvis yaw = −`pelvis_yaw` × amplitude × cos φ, list = −`pelvis_list` × amplitude × side (side is +1 in mid left stance). The centre of mass target sways toward the stance foot by an inverted-pendulum amount: 0.5 × step_width × (1 − 1/cosh(0.5 × omega × step time)) × min(speed / 0.4, 1). Hip height = `hip_height` × reach + ankle height − bob − drop, where bob = `bob` × amplitude² peaks at each double support and drop = `scramble_crouch` × low × reach. `hip_centre` = centre + sway + that height; `com_target` = centre + sway on x z, moved up the slope by `forward` × low when scrambling (70 % across the heading).
8. **Trunk.** Pelvis rotation = heading yaw × gait yaw/list × rest rotation. `Spine` and `Spine2` each take half of: counter-rotation of the shoulders (yaw × (1 + `counter_rotation`)), undoing the list, and the lean. `Head` takes the inverse of pelvis and spine so the gaze stays level. Each joint is set through `RigModel::fromRestDelta` and clamped to its limits. When scrambling, a tilt toward the slope is split: each spine joint bends up to `scramble_spine`, the pelvis tips for the rest, and the walk's lean fades by `low`.
9. **Scrambling tilt search** (only when `low` > 0 and the slope has a direction). It tries trunk tilts on a copy of the pose, with the hips moved by `BalanceState::offset` from the last tick, and measures the gap between the midpoint of the shoulders (`LeftArm`, `RightArm` anchors) and the ground. If the upright gap exceeds `scramble_shoulder`, a 10-step bisection finds the tilt that brings it to `scramble_shoulder`, no further than min(π/2 − slope + `scramble_past`, `scramble_lean`); the wanted tilt is that × low. If even the most tilt leaves the shoulders too far, `forward` grows (and shrinks again when there is tilt to spare) within 0..`scramble_forward`. `shoulder_gap` records the gap at the current tilt. `tilt` follows the wanted value with the 0.3 s filter.
10. **Arms.** Each shoulder swings `arm_bias` × amplitude ± `arm_swing` × amplitude × cos φ against the legs; each elbow bends `elbow` × amplitude plus `elbow_swing` × amplitude on its forward swing; the hands go to identity. Under a tilted trunk the upper arms are first turned back by the tilt so they hang with gravity.

Joints that the body file does not have (by name) are skipped.

## Parameters

No system parameters. It reads these `GaitParams` fields (defaults in brackets; see [GaitParams](../components/GaitParams.md)): `step_factor` 1.11, `step_exponent` 0.42, `max_stride_time` 1.6 s, `stance_share` 0.62, `stance_share_rate` −0.055, `reference_speed` 1.36 m/s, `step_width` 0.14 m, `leg_extension` 0.992, `hip_height` 1, `bob` 0.035 m, `pelvis_yaw` 0.07, `pelvis_list` 0.035, `counter_rotation` 0.6, `lean` 0.035, `lean_slope_gain` 0.5, `arm_swing` 0.32, `arm_bias` 0.05, `elbow` 0.17, `elbow_swing` 0.2, `acceleration` 1, `braking` 2.5, `turn_rate` 0.7, `min_speed` 0.05, `slope_slowdown` 1.5, `slope_speed_floor` 0.25, `step_rise` 0.35, `look_ahead` 0.8, `scramble` false, `scramble_from` 0.35, `scramble_full` 0.87, `scramble_crouch` 0.15, `scramble_shoulder` 0.3, `scramble_lean` 1.5, `scramble_past` 0.5, `scramble_forward` 0.45, `scramble_spine` 0.42.

The command comes from [GaitCommand](../components/GaitCommand.md): `speed` (1.36 m/s), `heading` (0, toward −z), `start` (0, 0).

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [HumanBotSpawn](../components/HumanBotSpawn.md) | read | tick | `ensureRig`: the first entity with it is the rig entity |
| [Rig](../components/Rig.md) | create, read | tick | emplaced by `ensureRig`; the `RigModel` gives joints, anchors, limits |
| [RigPose](../components/RigPose.md) | create, readwrite | tick | spawn pose from `ensureRig`; writes pelvis pose, `Spine`, `Spine2`, `Head`, arm joints; `teleport` on the first tick |
| [GaitCommand](../components/GaitCommand.md) | create, read | tick | `get_or_emplace`; speed, heading, start |
| [GaitParams](../components/GaitParams.md) | create, read | tick | `get_or_emplace`; laws and shapes |
| [GaitState](../components/GaitState.md) | create, readwrite | tick | clock, followed command, laws, slope, lean, scrambling state; foot geometry on the first tick |
| [BalanceState](../components/BalanceState.md) | read | tick | centre of mass height for `omega`; last tick's hip offset for the tilt search |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [HumanBot](../components/HumanBot.md) | read | tick | `ensureRig`: the body file |
| [GroundField](../components/GroundField.md) | create, read | tick | heights and normals under and ahead of the walker; `groundField()` emplaces a level plane at y = 0 if none |

## Side effects

- Throws `AssetError` on the first tick if the body has no `LeftUpLeg`/`LeftLeg`/`LeftFoot` (or right) joints, or a foot segment without a box shape.
- No randomness: the walk is deterministic (GAIT.5).

## Order and dependencies

First of the gait lane in the world's fixed list (run every physics step, 60 Hz in the scenes): `AgentFactory` (builds the `HumanBot`), `GroundPlane`/`GroundTerrain` (preinit), then `GaitBase` → [GaitFootIK](GaitFootIK.md) → [GaitHandIK](GaitHandIK.md) → [GaitBalance](GaitBalance.md) → [Fabrik](Fabrik.md) → [RigPoseApply](RigPoseApply.md) → `PhysicsStep` → `BodySync` → [GaitChecks](GaitChecks.md). It reads `BalanceState` from the previous tick. `GaitRoutes` (in `ik_demo_world`) runs before it and resets `GaitState` per route.

Scenes: through template `ik_world` (`ik_check`, `ik_check_terrain`, `ik_walk_slope`, `ik_walk_terrain`) and `ik_demo_world` (`walker_demo_gait`, `walker_demo_terrain`, `walker_demo_terrain_view`).

## Tests

`tests/unit/ik_gait.cpp`: GAIT.1 to GAIT.14 (level ground, slopes, speeds, starting / turning / stopping, determinism, terrain, steep ground, walls, joint speeds, observation lane, scrambling). `tests/unit/terrain_walker.cpp`: TW.7, TW.9, TW.10.
