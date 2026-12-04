# GaitBalance

`GaitBalanceSys` · [`src/logic/agents/gait.cpp`](../../../src/logic/agents/gait.cpp) · scope World · renderer no · folder [src/logic/agents](../folders/src/logic/agents/README.md)

Places the pelvis of the kinematic walker. The hips go as high as both legs reach (less a crouch held through the stride), and horizontally where the centre of mass of the fully solved pose sits on its target. When hands hold or reach, the trunk leans as far as they need. It fills `BalanceState`, which the gait systems read on the next tick.

## Behaviour

Only `tick`. Runs `gaitRig()` (see [GaitBase](GaitBase.md)) and returns until `GaitState::feet_ready`. `BalanceState` is `get_or_emplace`d.

1. **Hands** (when `hands_ready` and the body has `Spine` and `Spine2`). The centre of mass target moves toward each palm by `hand_support` × `grip` of the way. Every arm whose `IKTarget` is enabled is collected with its goal; a disabled one gets `deficit` = 0. The spine joints as `GaitBase` left them are the base. The trunk lean of the last tick (`GaitState::trunk_reach`) decays with time constant `trunk_return`. The trunk is handled when an arm is active or some lean is left.
2. **Leg goals.** For each leg, the goal is copied from its `IKTarget`, and the hip joint's offset from `hip_centre` is taken from the pelvis rotation.
3. **Crouch bias.** At each heel strike (or while standing) `wanted` = 1.05 × the step's worst reach deficit + 2 mm (0 if none) and the deficit restarts. `bias` follows `wanted` with time constant `crouch_time`, so the hips settle smoothly instead of dipping at the same moment of every step.
4. **Height function.** For a hip centre, the highest the hips can be with each ankle goal within `reach` (Pythagoras on the horizontal distance); then no higher than nominal (`hip_centre.y`) − `bias`. When scrambling (or a lift is left): the hips must stay at least `fold` from each ankle (the knee's stop); `lift` holds them up for that, but reach comes first. The needed lift and the reach room left are recorded.
5. **Iteration** (up to `balance_iterations`, at least 1):
   - Hip height from the function above; `RigPose::root_position` = hip − root rotation × pivot (written to the rig's pose).
   - Trunk: the spine is reset to its base turned by the current lean (half on each spine joint, each clamped to its limits). Up to 6 passes: for each active arm whose goal is further from its shoulder than `hand_reach` × arm reach, the shortfall vector is summed; the lean grows by cross(lever, 0.6 × shortfall) / |lever|² where the lever runs from the bottom of the spine to the midpoint of the shoulders, capped at `trunk_reach` rad.
   - A copy of the pose gets both legs and the active arms solved with `solveChain` (with each chain's limits and yield). Its centre of mass (mass fractions of the body file) is compared with the target on x z; `error` is the distance. It stops under `balance_tolerance`, else the hips move by the error and it tries again.
6. **Results.** `crouch` = nominal − hip height, `offset` = hip − `hip_centre`. Scrambling: `lift_room_step` keeps the least room; `lift` approaches min(needed lift, last step's room) at 0.3 m/s. With the trunk: `trunk_reach` is stored; each active hand's `deficit` = how far its goal is beyond `hand_reach` of its shoulder; a planted hand with a deficit over 5 mm is released at once (`Releasing`, and `wait` = 0.6 s if it held under 0.25 s). `deficit` (step's worst) and `wanted` are updated from nominal − the reach limit.
7. **Centre of mass.** Velocity is the change of the solved centre of mass over dt, filtered by `velocity_smoothing` (the first time: heading × speed). `ground` = height under it; `xcom` = com + velocity / omega on the ground; `lead` = how far `xcom` is ahead of the reference point along the heading. `valid` = true.
8. **Support.** Convex hull (monotone chain) of the four sole corners of each current print, the next print of a planned swing foot, and the planted palms; `outside` = distance of the centre of mass outside it.
9. **Capture measures.** `lateral_margin` = the least distance from `xcom` to a stance foot's outer edge. On a heel strike tick, `captured` = true and `capture_error` = heel − (xcom − capture_offset) along the heading, corrected for the time since the strike within the tick.

The legs and arms are not written to `RigPose` here (only the hips and the spine): [Fabrik](Fabrik.md) solves them for real right after.

## Parameters

No system parameters. `GaitParams` fields used (defaults): `balance_iterations` 8, `balance_tolerance` 3e-4 m, `crouch_time` 0.35 s, `velocity_smoothing` 0.08 s, `hand_reach` 0.97, `hand_support` 0.1, `trunk_reach` 0.35 rad, `trunk_return` 0.4 s. See [GaitParams](../components/GaitParams.md).

## Components

| Component | Access | When | What for |
|---|---|---|---|
| [HumanBotSpawn](../components/HumanBotSpawn.md) | read | tick | `ensureRig` |
| [Rig](../components/Rig.md) | create, read | tick | forward kinematics, centre of mass |
| [RigPose](../components/RigPose.md) | create, readwrite | tick | writes `root_position` and the `Spine`, `Spine2` joints |
| [GaitCommand](../components/GaitCommand.md) | create | tick | only `gaitRig`'s `get_or_emplace` |
| [GaitParams](../components/GaitParams.md) | create, read | tick | balance and hand parameters |
| [GaitState](../components/GaitState.md) | create, readwrite | tick | reads feet, hip centre, targets, laws; writes `trunk_reach`, hands' `deficit`, releases a planted hand |
| [BalanceState](../components/BalanceState.md) | create, readwrite | tick | every field |
| [IKChain](../components/IKChain.md) | read | tick | joints, pole, limits, yield of legs and active arms |
| [IKTarget](../components/IKTarget.md) | read | tick | goals of legs and arms; arms' `enabled` |

## Context variables

| Variable | Access | When | What for |
|---|---|---|---|
| [HumanBot](../components/HumanBot.md) | read | tick | `ensureRig` |
| [GroundField](../components/GroundField.md) | create, read | tick | ground height under the centre of mass; `groundField()` emplaces a level plane if none |

## Side effects

None beyond the components above.

## Order and dependencies

After [GaitFootIK](GaitFootIK.md) and [GaitHandIK](GaitHandIK.md) (it reads their targets), before [Fabrik](Fabrik.md). Its `BalanceState` is read on the next tick by [GaitBase](GaitBase.md) (`omega`, tilt search), `GaitFootIK` (`offset`, `lead`), `GaitHandIK` (`offset`) and in the same tick by [GaitChecks](GaitChecks.md). Scenes: templates `ik_world` (`ik_check`, `ik_check_terrain`, `ik_walk_slope`, `ik_walk_terrain`) and `ik_demo_world` (`walker_demo_gait`, `walker_demo_terrain`, `walker_demo_terrain_view`).

## Tests

`tests/unit/ik_gait.cpp`: GAIT.1 to GAIT.4 (centre of mass error, support, lateral margin, capture error), GAIT.7, GAIT.12, GAIT.14 (trunk lean for the hands, hip lift). `tests/unit/terrain_walker.cpp`: TW.7 (hip height on slopes).
