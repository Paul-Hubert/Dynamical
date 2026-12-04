# GaitChecks

`GaitChecksSys` · [`src/logic/agents/gait.cpp`](../../../src/logic/agents/gait.cpp) · scope World · renderer no · folder [src/logic/agents](../folders/src/logic/agents/README.md)

Measures the kinematic walk on the physics bodies, after `BodySync` has read them back: soles and palms against the ground and their prints, joints against their limits, IK residuals, balance. It keeps this tick's values and the worst since `GaitReport::settle` seconds. Tests and the `GaitView` viewer read the report.

## Behaviour

Only `tick`. Runs `gaitRig()` (see [GaitBase](GaitBase.md)); returns until `GaitState::feet_ready` and while the `HumanBot` context variable is missing or not built. `GaitReport` is `get_or_emplace`d. Segment poses come from `HumanBot::state` (the `RagdollState` `BodySync` wrote).

1. **Feet.** For each foot and each of the four sole corners (from the foot segment's body pose): a heel strike counts a step. A corner is planted when the contact is `Flat`, or `Heel` for the heel corners, or `Toe` for the toe corners. The signed distance to the ground below (along the normal) gives `penetration` (any corner) and `contact_error` (planted corners). A planted corner records where it was planted (again at each strike); `slip` = how far it has moved since. With `Flat` contact, `sole_angle` = angle between the sole's normal and the print's. `gap` = worst `Footprint::gap` of the stance feet. If the ground's version changed, the planted points are forgotten.
2. **Limits.** For every joint, the rotation between its parent and child bodies: `limit_excess` against the IK limits (`RigModel::limits`), `body_limit_excess` against the body file's; `worst_joint` is the joint that set a new maximum.
3. **IK.** From the leg chains' last solve: `ik_position` / `ik_rotation` for stance legs, `swing_ik_*` for swing legs, `ik_limit`; `relief` = worst stance `FootState::relief`. `capture_error` from `BalanceState` when a heel struck.
4. **Hands** (when `hands_ready`). For planted palms: penetration, contact error and slip of the four palm corners as for the soles (searched 1 m above, 4 m down), and arm IK residuals. After `settle`: `hand_ticks` per planted tick, `hand_holds` per new hold, `max_arm_limit` from solved arm chains.
5. `ticks` += 1. Before `settle` (2 s of gait time) it stops here.
6. **Worst values since settle**: the `max_*` of everything above, `max_low`, `min_hip_height` (hips over the reference point), `yielded` (+1 on a tick where a leg chain yielded), `max_gap`, and from `BalanceState`: `max_capture_error`, `max_com_error`, `max_outside`, `min_lateral_margin`. At the first settled tick `settle_time` and `settle_com` are recorded; `mean_speed` = horizontal centre of mass travel since then / elapsed time.

## Parameters

None. `GaitReport::settle` (2 s) is a field of the component.

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [HumanBotSpawn](../components/HumanBotSpawn.md) | read | tick | `ensureRig` |
| [Rig](../components/Rig.md) | create, read | tick | limits, foot and palm geometry |
| [RigPose](../components/RigPose.md) | create | tick | only through `ensureRig` |
| [GaitCommand](../components/GaitCommand.md) | create | tick | only `gaitRig`'s `get_or_emplace` |
| [GaitParams](../components/GaitParams.md) | create | tick | only `gaitRig`'s `get_or_emplace` |
| [GaitState](../components/GaitState.md) | create, read | tick | feet and hands contact and prints, time, low, hip centre |
| [BalanceState](../components/BalanceState.md) | read | tick | capture, centre of mass error, outside, margin, com, offset |
| [GaitReport](../components/GaitReport.md) | create, readwrite | tick | every field |
| [IKChain](../components/IKChain.md) | read | tick | last solve of legs and arms |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [HumanBot](../components/HumanBot.md) | read | tick | `built`, `state` (segment poses after `BodySync`); `ensureRig` |
| [GroundField](../components/GroundField.md) | create, read | tick | distance of sole and palm corners to the surface, `version`; `groundField()` emplaces a level plane if none |

## Side effects

None beyond the components above.

## Order and dependencies

Last of the gait lane: after `PhysicsStep` and `BodySync` (it measures the bodies, not the `RigPose`). Scenes: templates `ik_world` (`ik_check`, `ik_check_terrain`, `ik_walk_slope`, `ik_walk_terrain`) and `ik_demo_world` (`walker_demo_gait`, `walker_demo_terrain`, `walker_demo_terrain_view`). `GaitRoutes` resets `is_planted` and `settle_time` at each new route.

## Tests

The report is what `tests/unit/ik_gait.cpp` GAIT.1 to GAIT.14 check, and `tests/unit/terrain_walker.cpp` TW.9 and TW.10 (gait demos).
